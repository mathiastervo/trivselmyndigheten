import * as path from 'path';
import * as cdk from 'aws-cdk-lib';
import * as acm from 'aws-cdk-lib/aws-certificatemanager';
import * as cloudfront from 'aws-cdk-lib/aws-cloudfront';
import * as origins from 'aws-cdk-lib/aws-cloudfront-origins';
import * as route53 from 'aws-cdk-lib/aws-route53';
import * as targets from 'aws-cdk-lib/aws-route53-targets';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as s3deploy from 'aws-cdk-lib/aws-s3-deployment';
import { Construct } from 'constructs';

export interface CustomDomain {
  domainName: string;
  zone: route53.IHostedZone;
  certificate: acm.ICertificate;
}

export interface SiteStackProps extends cdk.StackProps {
  /** The folder to deploy, for example apps/interval-timer/public. It may have a fonts/ subfolder. */
  sourceDir: string;
  /** When omitted, the site is served on the default cloudfront.net domain. */
  customDomain?: CustomDomain;
  /** Origins allowed to read the files cross-origin (the shell loads the timer's manifest and script). */
  corsOrigins?: string[];
}

export class SiteStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props: SiteStackProps) {
    super(scope, id, props);

    const { customDomain } = props;

    const bucket = new s3.Bucket(this, 'SiteBucket', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      encryption: s3.BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });

    const responseHeadersPolicy = props.corsOrigins?.length
      ? new cloudfront.ResponseHeadersPolicy(this, 'CorsPolicy', {
          comment: 'Allow the shell to read the timer manifest and script',
          corsBehavior: {
            accessControlAllowOrigins: props.corsOrigins,
            accessControlAllowMethods: ['GET', 'HEAD'],
            accessControlAllowHeaders: ['Content-Type'],
            accessControlAllowCredentials: false,
            originOverride: true,
          },
        })
      : undefined;

    const distribution = new cloudfront.Distribution(this, 'Distribution', {
      defaultRootObject: 'index.html',
      ...(customDomain && {
        domainNames: [customDomain.domainName],
        certificate: customDomain.certificate,
      }),
      minimumProtocolVersion: cloudfront.SecurityPolicyProtocol.TLS_V1_2_2021,
      priceClass: cloudfront.PriceClass.PRICE_CLASS_100,
      defaultBehavior: {
        // S3BucketOrigin.withOriginAccessControl creates the OAC and bucket policy.
        origin: origins.S3BucketOrigin.withOriginAccessControl(bucket),
        viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        compress: true,
        responseHeadersPolicy,
      },
    });

    if (customDomain) {
      const target = route53.RecordTarget.fromAlias(new targets.CloudFrontTarget(distribution));
      new route53.ARecord(this, 'AliasA', {
        zone: customDomain.zone,
        recordName: customDomain.domainName,
        target,
      });
      new route53.AaaaRecord(this, 'AliasAAAA', {
        zone: customDomain.zone,
        recordName: customDomain.domainName,
        target,
      });
    }

    // Only a public folder is deployed. It has a fonts/ subfolder.
    const siteDir = props.sourceDir;

    // Fonts get their own deployment so they can be served as font/woff2.
    const fonts = new s3deploy.BucketDeployment(this, 'DeployFonts', {
      sources: [s3deploy.Source.asset(path.join(siteDir, 'fonts'))],
      destinationBucket: bucket,
      destinationKeyPrefix: 'fonts',
      contentType: 'font/woff2',
      cacheControl: [s3deploy.CacheControl.fromString('public, max-age=31536000, immutable')],
    });

    const pages = new s3deploy.BucketDeployment(this, 'Deploy', {
      sources: [s3deploy.Source.asset(siteDir)],
      exclude: ['fonts/*'],
      // File names have no hash, so browsers must check for new versions.
      cacheControl: [s3deploy.CacheControl.noCache()],
      destinationBucket: bucket,
      distribution,
      distributionPaths: ['/*'],
    });
    pages.node.addDependency(fonts);

    new cdk.CfnOutput(this, 'CloudFrontUrl', {
      value: `https://${distribution.distributionDomainName}`,
    });
    if (customDomain) {
      new cdk.CfnOutput(this, 'Url', { value: `https://${customDomain.domainName}` });
    }
  }
}
