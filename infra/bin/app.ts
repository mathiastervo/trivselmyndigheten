import * as fs from 'fs';
import * as path from 'path';
import * as cdk from 'aws-cdk-lib';
import * as acm from 'aws-cdk-lib/aws-certificatemanager';
import { CertificateStack } from '../lib/certificate-stack';
import { DnsStack } from '../lib/dns-stack';
import { ShellStack } from '../lib/shell-stack';
import { SiteStack } from '../lib/site-stack';

// Environment-specific values live in infra/.env, which is not committed.
// See .env.example. Variables that are already set in the shell win.
const envFile = path.join(__dirname, '..', '.env');
if (fs.existsSync(envFile)) process.loadEnvFile(envFile);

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

// Only a public folder of an app is ever deployed.
const publicDir = (...parts: string[]) => path.join(__dirname, '..', '..', ...parts, 'public');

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
    sourceDir: publicDir('apps', 'interval-timer'),
    customDomain: { domainName, zone: dns.zone, certificate: cert.certificate },
    // The shell on the top domain loads the timer's manifest and script.
    corsOrigins: [`https://${zoneName}`],
  });

  // The shell lives on the top domain. It has its own certificate, and the
  // timer's certificate is left as it is.
  const shellCert = new CertificateStack(app, 'ShellCert', {
    env: certEnv,
    domainName: zoneName,
    // www must be on the certificate, or browsers stop at a certificate error before the redirect.
    subjectAlternativeNames: [`www.${zoneName}`],
    zoneName,
  });
  shellCert.addDependency(dns);

  // The shell gets the certificate ARN from the environment instead of through a
  // cross-region reference. Those references kept the old ARN when the certificate
  // was replaced. Deploy ShellCert, then set SHELL_CERTIFICATE_ARN to its CertificateArn output.
  const shellCertificateArn = process.env.SHELL_CERTIFICATE_ARN;
  if (!shellCertificateArn) {
    throw new Error('Set SHELL_CERTIFICATE_ARN in infra/.env (see .env.example)');
  }
  new ShellStack(app, 'ShellSite', {
    env: euEnv,
    domainName: zoneName,
    zone: dns.zone,
    certificate: acm.Certificate.fromCertificateArn(app, 'ShellCertificate', shellCertificateArn),
  });

  // "Aziz, ljus!" has its own site, like the timer. Its certificate ARN is passed
  // the same way as the shell's. Until AZIZ_CERTIFICATE_ARN is set, only AzizCert
  // is part of the app, so that the certificate can be created first.
  const azizDomain = `aziz.${zoneName}`;
  const azizCert = new CertificateStack(app, 'AzizCert', {
    env: certEnv,
    domainName: azizDomain,
    zoneName,
  });
  azizCert.addDependency(dns);

  const azizCertificateArn = process.env.AZIZ_CERTIFICATE_ARN;
  if (azizCertificateArn) {
    new SiteStack(app, 'AzizSite', {
      env: euEnv,
      sourceDir: publicDir('apps', 'aziz'),
      customDomain: {
        domainName: azizDomain,
        zone: dns.zone,
        certificate: acm.Certificate.fromCertificateArn(app, 'AzizCertificate', azizCertificateArn),
      },
      // The shell loads the manifest and script from here.
      corsOrigins: [`https://${zoneName}`],
    });
  }
} else {
  new SiteStack(app, 'IntervalTimerSite', {
    env: euEnv,
    sourceDir: publicDir('apps', 'interval-timer'),
  });
}
