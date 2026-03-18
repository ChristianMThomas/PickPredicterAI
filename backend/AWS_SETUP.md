# AWS Setup Guide — PickPredictAI

Free-tier deployment: single EC2 t2.micro + RDS db.t3.micro + S3.

---

## 1. VPC & Security Groups

### VPC
Use the default VPC (or create a new one). Ensure you have at least 2 availability zones for RDS.

### Security Groups

**`ec2-sg`** (attach to EC2):
| Type | Protocol | Port | Source |
|---|---|---|---|
| HTTP | TCP | 80 | 0.0.0.0/0 |
| HTTPS | TCP | 443 | 0.0.0.0/0 |
| SSH | TCP | 22 | Your IP only |

**`rds-sg`** (attach to RDS):
| Type | Protocol | Port | Source |
|---|---|---|---|
| PostgreSQL | TCP | 5432 | ec2-sg (security group ID) |

---

## 2. Launch EC2 Instance

1. **AMI**: Ubuntu Server 22.04 LTS (64-bit x86)
2. **Instance type**: t2.micro (free tier)
3. **Key pair**: Create or select an existing key pair
4. **Security group**: `ec2-sg`
5. **Storage**: 20 GB gp3 (free tier = 30 GB)
6. Launch

### Create 2 GB Swap (CRITICAL — prevents OOM on 1 GB RAM)

```bash
ssh -i your-key.pem ubuntu@<EC2_PUBLIC_IP>

sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
free -h   # verify swap shows 2.0G
```

### Install Docker

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker ubuntu
newgrp docker   # or log out and back in
docker compose version   # verify
```

---

## 3. RDS PostgreSQL

1. Go to **RDS → Create database**
2. **Engine**: PostgreSQL 16
3. **Template**: Free tier
4. **DB instance class**: db.t3.micro
5. **Storage**: 20 GB gp2, autoscaling OFF
6. **DB instance identifier**: `pickpredict-db`
7. **Master username**: `pickpredict`
8. **Master password**: (save securely)
9. **VPC**: same VPC as EC2
10. **Public access**: No
11. **Security group**: `rds-sg`
12. **Initial database name**: `pickpredict`
13. Create database (takes ~5 min)

### Run Schema

```bash
# From EC2, install psql client
sudo apt-get install -y postgresql-client

# Run schema against RDS
psql -h <RDS_ENDPOINT> -U pickpredict -d pickpredict -f /home/ubuntu/pick-predict-ai/backend/db/schema.sql
```

---

## 4. S3 Buckets

### Frontend bucket (`pick-predict-ai-frontend`)

```bash
# Create bucket (replace us-east-1 with your region)
aws s3 mb s3://pick-predict-ai-frontend --region us-east-1

# Enable static website hosting
aws s3 website s3://pick-predict-ai-frontend \
  --index-document index.html \
  --error-document index.html

# Public read policy
cat > /tmp/public-policy.json << 'EOF'
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "PublicReadGetObject",
    "Effect": "Allow",
    "Principal": "*",
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::pick-predict-ai-frontend/*"
  }]
}
EOF
aws s3api put-bucket-policy \
  --bucket pick-predict-ai-frontend \
  --policy file:///tmp/public-policy.json

# Disable Block Public Access
aws s3api put-public-access-block \
  --bucket pick-predict-ai-frontend \
  --public-access-block-configuration "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"
```

### Assets bucket (`pick-predict-ai-assets`) — private

```bash
aws s3 mb s3://pick-predict-ai-assets --region us-east-1
# No public access policy — default is private. Good.
```

---

## 5. IAM Role for EC2 → S3

1. **IAM → Roles → Create role**
2. **Trusted entity**: AWS service → EC2
3. **Permissions**: Create inline policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::pick-predict-ai-assets/*"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:PutObject", "s3:DeleteObject", "s3:GetObject"],
      "Resource": "arn:aws:s3:::pick-predict-ai-frontend/*"
    },
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": [
        "arn:aws:s3:::pick-predict-ai-assets",
        "arn:aws:s3:::pick-predict-ai-frontend"
      ]
    }
  ]
}
```

4. Name the role `ec2-pickpredict-role`
5. **Attach the role to your EC2 instance**: EC2 → Instances → select instance → Actions → Security → Modify IAM role

With this role, `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in `.env` stay blank — boto3 picks up credentials from the instance metadata service.

---

## 6. Deploy Backend (First Time)

```bash
# Copy repo to EC2
scp -r -i your-key.pem ./backend ubuntu@<EC2_PUBLIC_IP>:/home/ubuntu/backend

# SSH in
ssh -i your-key.pem ubuntu@<EC2_PUBLIC_IP>

cd /home/ubuntu/backend

# Configure environment
cp .env.example .env
nano .env   # fill in DB_HOST (RDS endpoint), DB_PASSWORD, JWT_SECRET (≥32 chars), SYNC_SECRET, DOMAIN

# Bootstrap TLS certificates (one time)
chmod +x nginx/init-letsencrypt.sh
./nginx/init-letsencrypt.sh your-domain.com you@example.com

# Start all services
docker compose up -d --build
docker compose logs -f   # watch startup
```

---

## 7. Deploy Frontend to S3

```bash
# Build static export locally
npm run build    # produces out/

# Sync to S3
aws s3 sync out/ s3://pick-predict-ai-frontend --delete
```

Frontend URL: `http://pick-predict-ai-frontend.s3-website-us-east-1.amazonaws.com`

For a custom domain, point a CNAME/ALIAS record to the S3 website endpoint, or use CloudFront.

---

## 8. Systemd Auto-restart on EC2 Reboot

```bash
sudo tee /etc/systemd/system/pickpredict.service << 'EOF'
[Unit]
Description=PickPredictAI Docker Compose
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ubuntu/backend
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
User=ubuntu

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable pickpredict.service
sudo systemctl start pickpredict.service
```

---

## 9. Billing Alert

1. **AWS Billing → Budgets → Create budget**
2. **Budget type**: Cost budget
3. **Amount**: $5/month
4. **Alert**: 80% of budgeted amount → email notification
5. This catches any unexpected charges before they compound.

---

## Quick Reference

| Resource | Free Tier Limit | Notes |
|---|---|---|
| EC2 t2.micro | 750 hrs/month | 1 instance = free all month |
| RDS db.t3.micro | 750 hrs/month | Single-AZ only |
| S3 | 5 GB storage, 20K GET, 2K PUT | Well within limits |
| Data transfer out | 100 GB/month | First 12 months |

**Total expected cost: $0/month** for the first 12 months under normal load.
After free tier expires: ~$25–30/month.
