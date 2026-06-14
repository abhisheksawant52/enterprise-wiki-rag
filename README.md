# 📚 Enterprise Wiki RAG

![RAG](https://img.shields.io/badge/RAG-Enterprise-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Ready-green)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-blue)

## Overview
Enterprise knowledge assistant that indexes Confluence, SharePoint and internal documentation into a Retrieval-Augmented Generation platform.

## Architecture

Users -> FastAPI -> LangChain
                     -> Vector Store
                     -> Confluence
                     -> SharePoint

## Features
- Enterprise search
- Knowledge assistant
- Document ingestion
- CI/CD
- Kubernetes deployment
- Terraform provisioning

## Run

```bash
docker build -t enterprise-wiki-rag .
docker run -p 8000:8000 enterprise-wiki-rag
```
