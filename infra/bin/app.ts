import * as cdk from 'aws-cdk-lib';
import { CertificateStack } from '../lib/certificate-stack';
import { DnsStack } from '../lib/dns-stack';
import { ShellStack } from '../lib/shell-stack';
import { SiteStack } from '../lib/site-stack';

const app = new cdk.App();

// zoneName: the domain whose nameservers point at Route 53 (e.g. example.com).
// domainName: the site's hostname, equal to or inside zoneName (e.g. timer.example.com).
// customDomain: "true" once the registrar delegation works. Until then the
// site is served on the default cloudfront.net domain.
const zoneName: string = app.node.tryGetContext('zoneName');
const domainName: string = app.node.tryGetContext('domainName');
const customDomain = String(app.node.tryGetContext('customDomain')) === 'true';
if (!zoneName || !domainName) {
  throw new Error('Set zoneName and domainName in cdk.json (or pass them with -c)');
}
if (domainName !== zoneName && !domainName.endsWith(`.${zoneName}`)) {
  throw new Error(`domainName "${domainName}" must be equal to or inside zoneName "${zoneName}"`);
}

const account = process.env.CDK_DEFAULT_ACCOUNT;
const euEnv = { account, region: 'eu-north-1' };
// CloudFront requires its ACM certificate in us-east-1.
const certEnv = { account, region: 'us-east-1' };

const dns = new DnsStack(app, 'IntervalTimerDns', { env: euEnv, zoneName });

if (customDomain) {
  const cert = new CertificateStack(app, 'IntervalTimerCert', {
    env: certEnv,
    domainName,
    zoneName,
    crossRegionReferences: true,
  });
  cert.addDependency(dns);

  new SiteStack(app, 'IntervalTimerSite', {
    env: euEnv,
    crossRegionReferences: true,
    customDomain: { domainName, zone: dns.zone, certificate: cert.certificate },
    // The shell on the top domain loads the timer's manifest and script.
    corsOrigins: [`https://${zoneName}`],
  });

  // The shell lives on the top domain. It has its own certificate, and the
  // timer's certificate is left as it is.
  const shellCert = new CertificateStack(app, 'ShellCert', {
    env: certEnv,
    domainName: zoneName,
    zoneName,
    crossRegionReferences: true,
  });
  shellCert.addDependency(dns);

  new ShellStack(app, 'ShellSite', {
    env: euEnv,
    crossRegionReferences: true,
    domainName: zoneName,
    zone: dns.zone,
    certificate: shellCert.certificate,
  });
} else {
  new SiteStack(app, 'IntervalTimerSite', { env: euEnv });
}
