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

export interface ShellStackProps extends cdk.StackProps {
  /** The top domain, for example trivselmyndigheten.se. Must be the hosted zone's name. */
  domainName: string;
  zone: route53.IHostedZone;
  /** Certificate for domainName, issued in us-east-1. */
  certificate: acm.ICertificate;
}

/**
 * The start page that loads the apps. Separate from the timer's stack so that
 * each can be deployed on its own. Only shell/public is deployed.
 */
export class ShellStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props: ShellStackProps) {
    super(scope, id, props);

    const bucket = new s3.Bucket(this, 'ShellBucket', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      encryption: s3.BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });

    const wwwName = `www.${props.domainName}`;

    // 1. www redirects to the top domain (301), keeping path and query string.
    // 2. Paths without a file extension (such as /timer) get index.html, so that
    //    direct links work. Paths with an extension are left alone, so a missing
    //    file is an error from the origin (403), never index.html. No custom
    //    error responses are configured for the same reason.
    const rewrite = new cloudfront.Function(this, 'RewriteToIndex', {
      comment: 'Redirect www to the top domain, and serve /index.html for paths without a file extension',
      runtime: cloudfront.FunctionRuntime.JS_2_0,
      code: cloudfront.FunctionCode.fromInline(`function handler(event) {
  var request = event.request;
  var host = request.headers.host ? request.headers.host.value.toLowerCase() : '';
  if (host === '${wwwName}') {
    var parts = [];
    for (var key in request.querystring) {
      var q = request.querystring[key];
      var values = q.multiValue ? q.multiValue : [q];
      for (var i = 0; i < values.length; i++) {
        parts.push(values[i].value === '' ? key : key + '=' + values[i].value);
      }
    }
    var query = parts.length ? '?' + parts.join('&') : '';
    return {
      statusCode: 301,
      statusDescription: 'Moved Permanently',
      headers: { location: { value: 'https://${props.domainName}' + request.uri + query } }
    };
  }
  var last = request.uri.substring(request.uri.lastIndexOf('/') + 1);
  if (last.indexOf('.') === -1) {
    request.uri = '/index.html';
  }
  return request;
}`),
    });

    const distribution = new cloudfront.Distribution(this, 'Distribution', {
      defaultRootObject: 'index.html',
      domainNames: [props.domainName, wwwName],
      certificate: props.certificate,
      minimumProtocolVersion: cloudfront.SecurityPolicyProtocol.TLS_V1_2_2021,
      priceClass: cloudfront.PriceClass.PRICE_CLASS_100,
      defaultBehavior: {
        origin: origins.S3BucketOrigin.withOriginAccessControl(bucket),
        viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        compress: true,
        functionAssociations: [
          { function: rewrite, eventType: cloudfront.FunctionEventType.VIEWER_REQUEST },
        ],
      },
    });

    const target = route53.RecordTarget.fromAlias(new targets.CloudFrontTarget(distribution));
    new route53.ARecord(this, 'AliasA', { zone: props.zone, target });
    new route53.AaaaRecord(this, 'AliasAAAA', { zone: props.zone, target });
    new route53.ARecord(this, 'WwwAliasA', { zone: props.zone, recordName: wwwName, target });
    new route53.AaaaRecord(this, 'WwwAliasAAAA', { zone: props.zone, recordName: wwwName, target });

    const publicDir = path.join(__dirname, '..', '..', 'shell', 'public');

    // Fonts: font/woff2 and a long cache. Everything else is checked on every visit.
    const fonts = new s3deploy.BucketDeployment(this, 'DeployFonts', {
      sources: [s3deploy.Source.asset(path.join(publicDir, 'fonts'))],
      destinationBucket: bucket,
      destinationKeyPrefix: 'fonts',
      contentType: 'font/woff2',
      cacheControl: [s3deploy.CacheControl.fromString('public, max-age=31536000, immutable')],
    });

    const pages = new s3deploy.BucketDeployment(this, 'Deploy', {
      sources: [s3deploy.Source.asset(publicDir)],
      exclude: ['fonts/*'],
      cacheControl: [s3deploy.CacheControl.noCache()],
      destinationBucket: bucket,
      distribution,
      distributionPaths: ['/*'],
    });
    pages.node.addDependency(fonts);

    new cdk.CfnOutput(this, 'CloudFrontUrl', {
      value: `https://${distribution.distributionDomainName}`,
    });
    new cdk.CfnOutput(this, 'Url', { value: `https://${props.domainName}` });
  }
}
