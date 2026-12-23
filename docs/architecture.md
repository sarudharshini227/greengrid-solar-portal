# GreenGrid Solar Portal: Architecture and Design
Cloud: Azure | Region: centralindia | Resource group: RG-Birlasoft25

## 1. Architecture diagram
```mermaid
flowchart LR
  Dev[Developer VS Code] --> GH[GitHub repo]
  GH --> CI[GitHub Actions: test, build, approve, deploy]
  CI --> VM
  User[Operations user] -->|HTTP 80| NSG
  subgraph VNet 10.10.0.0/16
    subgraph Subnet 10.10.1.0/24
      NSG[NSG] --> VM[Ubuntu VM: Docker, Flask app]
    end
  end
  VM --> MON[Azure Monitor and alerts]
  VM --> ST[Storage account: artifacts and backup]
```

## 2. Resource inventory (planned)
| Resource | Name | Purpose |
|---|---|---|
| Virtual network | vnet-greengrid-dev | Private network |
| Subnet | snet-app-dev | Application subnet |
| NSG | nsg-greengrid-dev | Firewall |
| Public IP | pip-greengrid-dev | Access to portal |
| Network interface | nic-greengrid-dev | VM network |
| VM (Standard_B2s) | vm-greengrid-dev | Runs the app |
| Storage account | stgreengrid + suffix | Artifacts and backup |
| Managed identity | System assigned on VM | No stored passwords |

## 3. Network design
- VNet 10.10.0.0/16, subnet 10.10.1.0/24, default Azure routing.
- Inbound: port 80 for users; port 22 only from the admin IP.
- All other inbound traffic is denied.

## 4. Naming and tagging
Names: type-greengrid-environment.
Tags: Project=GreenGrid, Team=Saru, Environment=dev

## 5. Estimated monthly cost (USD, approximate)
| Item | Cost |
|---|---|
| VM Standard_B2s, 730 hours | 33 |
| OS disk (assumed) | 5 |
| Public IP (assumed) | 4 |
| Storage and monitoring (assumed) | 1 |
| Total | 43 |

## 6. AWS to Azure mapping
| AWS | Azure |
|---|---|
| VPC | VNet |
| EC2 | Virtual Machine |
| S3 | Blob Storage |
| Security Group | NSG |
| IAM role | Managed identity |
| CloudWatch | Azure Monitor |

## 7. Risks and limitations
- Single VM: no high availability.
- No DR in a second region.
- HTTP only, no HTTPS.
- Shared subscription: work only inside own resource group.
- Restricted permissions may block some identity features.