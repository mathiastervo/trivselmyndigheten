import * as cdk from 'aws-cdk-lib';
import * as route53 from 'aws-cdk-lib/aws-route53';
import { Construct } from 'constructs';

export interface DnsStackProps extends cdk.StackProps {
  zoneName: string;
}

/**
 * Hosted zone for the domain. Deploy this first, then set the NameServers
 * output as the domain's nameservers at the registrar. The certificate
 * validation in the next stack waits until that delegation works.
 */
export class DnsStack extends cdk.Stack {
  public readonly zone: route53.PublicHostedZone;

  constructor(scope: Construct, id: string, props: DnsStackProps) {
    super(scope, id, props);

    this.zone = new route53.PublicHostedZone(this, 'Zone', {
      zoneName: props.zoneName,
    });

    new cdk.CfnOutput(this, 'NameServers', {
      description: 'Set these as the domain nameservers at the registrar',
      value: cdk.Fn.join(', ', this.zone.hostedZoneNameServers!),
    });
  }
}
