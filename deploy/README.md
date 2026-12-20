# AWS setup

Not in use yet. The site is on GitHub Pages until this is done.

## Put it on AWS
You need an AWS account on the Paid plan, the domain registered in Route 53, and CloudFront enabled for the account. The setup creates a private S3 bucket, a CloudFront distribution with HTTPS, the domain's certificate and DNS records, a small contact form service, and a role that lets only this repository's `main` branch publish. No AWS keys are stored in GitHub.

1. Download `deploy/template.yaml` from this repository.
2. In AWS, switch the region to **US East (N. Virginia) us-east-1** and open **CloudFormation > Create stack > With new resources**.
3. Choose **Upload a template file** and pick `template.yaml`.
4. Name the stack `quantum-standards-zoo` and fill in:
   - **DomainName**: `quantumstandardszoo.org`, already filled in
   - **HostedZoneId**: from Route 53 > Hosted zones
   - **OwnerEmail**: where contact form submissions go
   - **GitHubSubject**: leave as is
5. Accept the box about IAM resources and create the stack. Expect it to take several minutes or more.
6. Click the link in the confirmation email from AWS, or contact form submissions will not arrive.
7. Copy the stack's **Outputs** into a new file, `deploy/aws.env`:

       AWS_ROLE_ARN=(DeployRoleArn)
       BUCKET=(BucketName)
       DISTRIBUTION_ID=(DistributionId)
       SITE_URL=(SiteUrl)

   Committing that file to `main` publishes the site. Every later push to `main` publishes it again.

Set a budget alert in AWS Billing before you start. `deploy/publish.sh` does the same publishing by hand, from AWS CloudShell.

## Remove it
Delete the CloudFormation stack. The bucket and the submissions table are kept on purpose, so delete them yourself.
