# Documentación Técnica — Proyecto Final ISW-341
**Universidad Católica Boliviana "San Pablo"**  
**Materia:** Computación en la Nube (ISW-341)  
**Estudiante:** Erwin Alejandro Ojeda Justiniano  
**Ruta:** A — Build & Modernize  
**Pilares:** Pilar 1 (Contenedores y Orquestación) + Pilar 2 (IaC con Terraform)  
**Docente:** Ing. Fabrizio Gustavo Bellido Parra  

---

## 1. Ficha Técnica del Proyecto Base

### Descripción
Sistema de gestión de pacientes y citas médicas (ABM/CRUD) desarrollado con arquitectura monolítica como punto de partida, posteriormente modernizado e inyectado con infraestructura cloud-native en AWS.

### Tecnologías
| Capa | Tecnología | Versión |
|---|---|---|
| Lenguaje | Python | 3.14.4 |
| Framework API | FastAPI | 0.115.x |
| ORM | SQLAlchemy | 2.x |
| Base de datos (local) | PostgreSQL | 15 |
| Base de datos (nube) | AWS RDS PostgreSQL | 16.9 |
| Contenedores | Docker | 29.1.3 |
| Orquestación | Kubernetes (K3s) | v1.35.5 |
| IaC | Terraform | v1.15.5 |
| Registry | GitHub Container Registry (GHCR) | - |
| Cloud Provider | AWS Academy Learner Lab | us-east-1 |

### Modelo de Datos
El sistema gestiona tres entidades principales:

**Paciente**
- `id` — clave primaria
- `nombre`, `apellido` — datos personales
- `ci` — cédula de identidad (único)
- `telefono`, `email` — contacto
- `fecha_nacimiento` — fecha
- `created_at` — timestamp de creación

**Medico**
- `id` — clave primaria
- `nombre`, `apellido` — datos personales
- `especialidad` — área médica
- `matricula` — número de matrícula (único)
- `created_at` — timestamp de creación

**Cita**
- `id` — clave primaria
- `paciente_id` — FK → Paciente
- `medico_id` — FK → Médico
- `fecha_hora` — datetime de la cita
- `motivo` — descripción
- `estado` — pendiente/confirmada/cancelada
- `created_at` — timestamp de creación

### Funcionalidad ABM
Cada entidad implementa las 5 operaciones CRUD:
- **POST** `/pacientes/` — crear paciente
- **GET** `/pacientes/` — listar pacientes
- **GET** `/pacientes/{id}` — obtener paciente
- **PUT** `/pacientes/{id}` — actualizar paciente
- **DELETE** `/pacientes/{id}` — eliminar paciente

(Mismos endpoints para `/medicos/` y `/citas/`)

### Pruebas Unitarias
Se implementaron 5 tests unitarios con pytest:
- `test_crear_paciente` — valida creación correcta
- `test_listar_pacientes` — valida listado
- `test_crear_medico` — valida creación de médico
- `test_crear_cita` — valida creación de cita con relaciones
- `test_eliminar_paciente` — valida eliminación y retorno 404

**Resultado:** 5 passed, 0 failed

---

## 2. Arquitectura de Red y Nube

### Topología AWS (us-east-1)
Internet
|
Internet Gateway
|
VPC (10.0.0.0/16)
|
├── Subred Pública 1 (10.0.1.0/24) — us-east-1a
│       |
│   EC2 t3.medium (K3s)
│   IP Pública: 44.204.104.208
│   Security Group: puerto 22, 80, 8000
│       |
│   K3s Cluster
│       ├── Namespace: clinica
│       ├── Deployment: clinica-app (2 réplicas)
│       ├── StatefulSet: clinica-postgres (local)
│       ├── Service: clinica-app-svc (ClusterIP)
│       ├── HPA: 2-5 réplicas / 70% CPU
│       └── Ingress: traefik
│
├── Subred Pública 2 (10.0.2.0/24) — us-east-1b
│
├── Subred Privada 1 (10.0.10.0/24) — us-east-1a
│       |
│   RDS PostgreSQL 16.9
│   Endpoint: clinica-postgres.czjiifxvf2nk.us-east-1.rds.amazonaws.com
│   Security Group: puerto 5432 (solo desde app-sg)
│
└── Subred Privada 2 (10.0.11.0/24) — us-east-1b
S3 Bucket: clinica-terraform-state-981572645518
└── dev/terraform.tfstate (backend remoto Terraform)
GHCR: ghcr.io/ojedaerwin123/clinica-app:latest
└── Imagen Docker multi-stage (73.6MB)
### Flujo de Datos
1. Cliente HTTP → Internet Gateway → EC2 (puerto 80)
2. Traefik Ingress → clinica-app-svc → Pod FastAPI
3. Pod FastAPI → RDS PostgreSQL (subred privada, puerto 5432)

---

## 3. Registro de Decisiones de Arquitectura (ADR)

### ADR-001: Uso de K3s en lugar de EKS

**Fecha:** 2026-06-09  
**Estado:** Aceptada  
**Decisor:** Erwin Alejandro Ojeda Justiniano  

#### Contexto y Problema
AWS Learner Lab no permite crear roles IAM adicionales. EKS requiere múltiples roles de servicio (AmazonEKSClusterRole, AmazonEKSNodeRole) que no pueden crearse con LabRole. Además el costo de EKS es $0.10/hora por clúster, lo que consumiría $72 del presupuesto de $50 en un mes.

#### Opciones Consideradas
1. **EKS** — servicio administrado de Kubernetes en AWS
2. **K3s en EC2** — Kubernetes ligero autohospedado
3. **ECS** — alternativa sin Kubernetes nativo

#### Decisión Tomada
**K3s en EC2 t3.medium**

**Justificación:**
- No requiere roles IAM adicionales, usa LabInstanceProfile existente
- Costo estimado $15/mes (EC2 t3.medium) vs $72/mes (EKS)
- Cumple completamente los requisitos del Pilar 1
- K3s es Kubernetes certificado CNCF, válido para el proyecto

#### Consecuencias
**Positivas:**
- Control total sobre configuración del clúster
- Bajo costo operativo dentro del presupuesto de $50
- Aprendizaje profundo de Kubernetes nativo

**Negativas:**
- Sin alta disponibilidad nativa (single-node control plane)
- Gestión manual del clúster (actualizaciones, backups)

---

### ADR-002: Uso de GHCR como Registry de Imágenes

**Fecha:** 2026-06-10  
**Estado:** Aceptada  
**Decisor:** Erwin Alejandro Ojeda Justiniano  

#### Contexto y Problema
AWS Learner Lab restringe la creación de repositorios ECR privados con LabRole. Se necesita un registry accesible desde la EC2 para descargar la imagen Docker de la aplicación.

#### Opciones Consideradas
1. **Amazon ECR** — registry privado de AWS
2. **GitHub Container Registry (GHCR)** — registry de GitHub
3. **Docker Hub** — registry público

#### Decisión Tomada
**GitHub Container Registry (GHCR)**

**Justificación:**
- No requiere permisos IAM adicionales en AWS
- Integración nativa con el repositorio de código en GitHub
- Gratuito para repositorios públicos
- La EC2 puede descargar la imagen directamente sin configuración adicional

#### Consecuencias
**Positivas:**
- Sin costo adicional en el presupuesto AWS
- Pipeline simplificado: push a GHCR desde WSL2, pull desde EC2
- Imagen pública accesible desde cualquier entorno

**Negativas:**
- Imagen pública (no privada) — aceptable para proyecto académico
- Dependencia de un servicio externo a AWS

---

## 4. Runbook — Guía de Despliegue

### Prerrequisitos
- WSL2 con Ubuntu instalado
- Docker, kubectl, k3d, Terraform, AWS CLI instalados
- Cuenta de AWS Academy Learner Lab activa
- Cuenta de GitHub con acceso a GHCR

### Paso 1 — Clonar el repositorio
```bash
git clone https://github.com/OjedaErwin123/Final_CompNube.git
cd Final_CompNube
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Paso 2 — Configurar credenciales AWS
En AWS Academy Learner Lab → AWS Details → Show:
```bash
mkdir -p ~/.aws
cat > ~/.aws/credentials << 'CREDS'
[default]
aws_access_key_id=TU_KEY
aws_secret_access_key=TU_SECRET
aws_session_token=TU_TOKEN
CREDS

cat > ~/.aws/config << 'CONF'
[default]
region = us-east-1
output = json
CONF

aws sts get-caller-identity
```

### Paso 3 — Aprovisionar infraestructura con Terraform
```bash
cd terraform/environments/dev
terraform init
terraform plan
terraform apply -auto-approve
```
Outputs esperados:
- `ec2_public_ip` — IP pública de la EC2
- `rds_endpoint` — endpoint de RDS

### Paso 4 — Construir y subir imagen Docker
```bash
cd ../../..
docker compose build
echo "TU_GITHUB_TOKEN" | docker login ghcr.io -u ojedaerwin123 --password-stdin
docker tag proyecto-cloud-app:latest ghcr.io/ojedaerwin123/clinica-app:latest
docker push ghcr.io/ojedaerwin123/clinica-app:latest
```

### Paso 5 — Desplegar en K3s (EC2)
```bash
# Descargar PEM del Learner Lab y copiarlo
chmod 400 ~/labsuser.pem

# Copiar manifiestos a EC2
scp -i ~/labsuser.pem -r k8s ubuntu@EC2_PUBLIC_IP:~/

# Conectarse y desplegar
ssh -i ~/labsuser.pem ubuntu@EC2_PUBLIC_IP
sudo kubectl apply -f ~/k8s/
sudo kubectl apply -f ~/k8s/
sudo kubectl get pods -n clinica
```

### Paso 6 — Verificar despliegue
```bash
# En la EC2
sudo kubectl get pods -n clinica
sudo kubectl get hpa -n clinica
sudo kubectl port-forward svc/clinica-app-svc 8000:80 -n clinica --address 0.0.0.0 &
curl http://localhost:8000/health
```

### Paso 7 — Destruir infraestructura (al finalizar)
```bash
# En WSL2
cd terraform/environments/dev
terraform destroy -auto-approve
```

---

## 5. Reporte de Consumo y Costos

### Recursos desplegados en AWS

| Recurso | Tipo | Costo estimado/hora | Horas uso | Costo estimado |
|---|---|---|---|---|
| EC2 | t3.medium | $0.0416/hr | 10 hrs | $0.42 |
| RDS | db.t3.micro | $0.017/hr | 10 hrs | $0.17 |
| S3 | Backend Terraform | $0.023/GB/mes | mínimo | $0.01 |
| VPC/IGW | - | Sin costo | - | $0.00 |
| **Total estimado** | | | | **~$0.60** |

### Presupuesto disponible
- Límite Learner Lab: **$50 USD**
- Consumo estimado del proyecto: **~$5-8 USD** (incluyendo pruebas)
- Margen disponible: **~$42-45 USD**

### Estrategia de control de costos
- Destruir infraestructura con `terraform destroy` al terminar cada sesión
- Usar instancias de menor costo (t3.micro/micro) cuando sea posible
- RDS con `skip_final_snapshot = true` para evitar costos de snapshot
- Sin NAT Gateway (costoso) — subredes públicas para EC2

