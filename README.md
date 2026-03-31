# 📄 Python PDF Extraction Tests

> Scripts de teste em Python para extração estruturada de dados de PDFs — delivery notes, cabeçalhos, tabelas, validação de totais e exportação para JSON.

---

## 📁 Estrutura do Repositório

```
py-extractpdf-tests/
│
├── pdf_reader.py              # Extração de dados de delivery notes (cabeçalho, produtos, carton totals)
├── pdf_processor.py           # Pipeline completa com extração, validação de cartons e exportação JSON
├── pdf_processor py.py        # Variante focada em notas de liquidação (formato espanhol: Fecha, Delegación, Ruta)
│
└── README.md
```

---

## ⚙️ Tecnologias

- **Linguagem:** Python
- **pdfplumber** — extração de texto e tabelas de PDFs
- **regex** — parsing de campos estruturados (datas, números, endereços)
- **json** — serialização e exportação de dados extraídos
- **collections.defaultdict** — agregação de quantidades por carton

---

## 🧠 Funcionalidades

- Extração de cabeçalhos de delivery notes (data, número, cliente, endereço de envio)
- Parsing de tabelas com produtos, tamanhos e quantidades por carton
- Validação cruzada: totais por carton (PDF vs JSON) e total delivery
- Suporte a separadores decimais com vírgula (formato europeu)
- Exportação dos dados extraídos para ficheiro JSON

---

## 🚀 Utilização

```bash
pip install pdfplumber
python pdf_reader.py
```

---

## 🏢 Desenvolvido na COSMOS-OMNI

Estes scripts foram desenvolvidos durante o estágio curricular na [COSMOS-OMNI](https://www.cosmosomni.com).

---

## 📬 Contacto

**Gonçalo Lopes Fernandes**
📧 gonzalo.fernandes@cosmosomni.com
📧 goncalo.fernandes.2022148@my.istec.pt
