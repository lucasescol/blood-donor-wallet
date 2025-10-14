# Blood Donor Wallet - DApp Cartesi

Um DApp (Aplicação Descentralizada) desenvolvido para gerenciar doações de sangue usando a tecnologia Cartesi. O sistema permite o cadastro de doadores e bancos de sangue, emissão de tokens de doação, e busca por compatibilidade sanguínea.

## � Sobre o Projeto

Este é um sistema descentralizado que gerencia doações de sangue, permitindo:
- Cadastro de doadores e bancos de sangue
- Emissão de tokens para controlar as doações
- Busca de doadores compatíveis por tipo sanguíneo
- Validação de tokens de doação

## 🛠️ Tecnologias

- **Python 3.x**
- **Cartesi Rollups**
- **Requests** (para comunicação HTTP)

## � Funcionalidades

### 1. Cadastro de Doador
Registra um novo doador no sistema.

**Payload:**
```json
{
    "action": "register_donor",
    "donor_data": {
        "name": "Joao Silva",
        "cpf": "12345678901",
        "blood_type": "A+",
        "birth_date": "1990-01-01",
        "phone": "(11) 99999-9999",
        "email": "joao@email.com"
    }
}
```

### 2. Cadastro de Banco de Sangue
Registra um banco de sangue/hospital.

**Payload:**
```json
{
    "action": "register_blood_bank",
    "bank_data": {
        "name": "Hospital ABC",
        "cnpj": "12345678000199",
        "address": "Rua das Flores, 123",
        "phone": "(11) 3333-3333",
        "email": "contato@hospitalabc.com"
    }
}
```

### 3. Registrar Doação
Registra uma doação e emite um token válido por 360 dias.

**Payload:**
```json
{
    "action": "donation",
    "donor_cpf": "12345678901"
}
```

### 4. Buscar Doadores Compatíveis
Encontra doadores compatíveis com um tipo sanguíneo específico.

**Payload:**
```json
{
    "action": "search_donors",
    "blood_type": "A+"
}
```

### 5. Validar Token
Verifica se um token de doação é válido e não expirou.

**Payload:**
```json
{
    "action": "validate",
    "token_id": "101698765432101"
}
```

### 6. Listar Dados
- `list_donors` - Lista todos os doadores ativos
- `list_blood_banks` - Lista todos os bancos de sangue ativos  
- `list_tokens` - Lista todos os tokens emitidos

## 🩸 Compatibilidade Sanguínea

O sistema segue as regras médicas de compatibilidade:

| Tipo | Pode Receber De |
|------|----------------|
| **O-** | O- (Doador Universal) |
| **O+** | O+, O- |
| **A-** | A-, O- |
| **A+** | A+, A-, O+, O- |
| **B-** | B-, O- |
| **B+** | B+, B-, O+, O- |
| **AB-** | A-, B-, AB-, O- |
| **AB+** | Todos (Receptor Universal) |

## 📁 Estrutura do Projeto

```
backend/
├── dapp.py              # Aplicação principal
├── requirements.txt     # Dependências Python
├── Dockerfile          # Container Docker
└── README.md           # Esta documentação
```

## 🔒 Validações

O sistema possui validações para:
- CPF único por doador
- CNPJ único por banco de sangue
- Tipos sanguíneos válidos (A+, A-, B+, B-, AB+, AB-, O+, O-)
- Campos obrigatórios em todos os cadastros
- Validade dos tokens (360 dias após emissão)
