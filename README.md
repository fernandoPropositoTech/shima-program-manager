
# Shima Program Manager

Sistema de Gestão e Versionamento de Programas Industriais para máquinas de malharia computadorizada Shima Seiki.

## 1. Sobre o projeto

O Shima Program Manager é um projeto desenvolvido a partir de uma necessidade real da indústria têxtil, identificada durante mais de 20 anos de experiência profissional no setor.

O objetivo é organizar, armazenar, localizar e controlar programas industriais, reduzindo riscos de perda de arquivos, retrabalho e utilização de versões incorretas durante o desenvolvimento e a produção de peças de malharia.

O projeto também integra as atividades acadêmicas da disciplina Projeto de Software do curso de Análise e Desenvolvimento de Sistemas.

## 2. Problema identificado

Atualmente, parte do gerenciamento dos programas industriais é realizada manualmente, utilizando pastas locais e dispositivos USB.

Esse processo apresenta dificuldades como:

- Falta de controle centralizado dos programas.
- Dificuldade para localizar arquivos.
- Ausência de histórico organizado de alterações.
- Risco de sobrescrever programas originais.
- Dificuldade para identificar programas aprovados.
- Retrabalho durante o desenvolvimento de peças.

## 3. Objetivos

- Centralizar o gerenciamento dos programas industriais.
- Preservar os arquivos originais.
- Implementar o controle de versões.
- Melhorar a rastreabilidade das alterações.
- Facilitar a localização dos programas.
- Reduzir riscos operacionais e retrabalho.
- Apoiar os profissionais de desenvolvimento e produção.

## 4. Fluxo operacional

```text
APEX
  |
  v
Programa original (.000)
  |
  v
Repositório local
  |
  v
Dispositivo USB
  |
  v
Máquina Shima Seiki
  |
  v
Programa ajustado (.112)
  |
  v
Identificação do programa
  |
  v
Importação do ajuste
  |
  v
Histórico de versões (planejado)
  |
  v
Aprovação do programa
```

## 5. Funcionalidades implementadas

- Localização de programas industriais.
- Cadastro seguro de programas originais (.000).
- Envio de arquivos para dispositivo USB simulado.
- Simulação de retorno de programas ajustados (.112).
- Identificação de programas e clientes.
- Importação segura de arquivos ajustados.
- Processamento de arquivos em lote.
- Comparação de arquivos.
- Proteção dos programas originais.
- Aprovação manual de programas.
- Detecção de unidades removíveis no Windows.
- Testes automatizados dos módulos.

## 6. Funcionalidades planejadas

- Interface web local.
- Cadastro de clientes.
- Cadastro de programas industriais pela interface.
- Banco de dados relacional.
- Histórico completo de versões.
- Recuperação de versões anteriores.
- Consulta por cliente, código e modelo.
- Controle de aprovação pela interface.
- Autenticação de usuários.
- Controle de permissões.
- Backup e recuperação de dados.

## 7. Tecnologias

### Implementação atual

- Python
- Pathlib
- Shutil
- Unittest
- Git
- GitHub
- Windows

### Arquitetura planejada

- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Jinja2
- HTML
- CSS
- Uvicorn

## 8. Arquitetura proposta

O sistema utilizará uma arquitetura monolítica organizada em camadas, separando a interface, as regras de negócio e o armazenamento de dados.

```text
Interface Web
HTML / CSS / Jinja2
        |
        v
API - FastAPI
        |
        v
Regras de negócio - Python
        |
        v
Camada de persistência - SQLAlchemy
        |
        +----------------------+
        |                      |
        v                      v
Banco SQLite            Arquivos locais
Metadados               Programas industriais
```

A aplicação será executada localmente, sem depender de conexão permanente com a internet.

## 9. Estrutura do projeto

```text
shima-program-manager/
|
|-- app/
|   |-- __init__.py
|   |-- config.py
|   |-- program_finder.py
|   |-- program_sender.py
|   |-- shima_simulator.py
|   |-- return_identifier.py
|   |-- adjustment_importer.py
|   |-- batch_processor.py
|   |-- program_registrar.py
|   |-- program_approver.py
|   |-- removable_drive_detector.py
|
|-- tests/
|-- repository/
|-- simulated_usb/
|-- .gitignore
|-- README.md
```

## 10. Modelagem de dados proposta

### Cliente

- id
- nome

### Programa

- id
- cliente_id
- codigo
- modelo
- tipo_maquina

### VersaoPrograma

- id
- programa_id
- numero_versao
- extensao
- caminho_arquivo
- data_criacao
- hash_arquivo
- observacoes
- status_aprovacao

### Relacionamentos

```text
Cliente (1) -------- (N) Programa

Programa (1) ------- (N) VersaoPrograma
```

Um cliente pode possuir vários programas.

Um programa pode possuir várias versões.

Cada versão pertence a um único programa.

O SQLite será responsável pelo armazenamento dos metadados, enquanto os arquivos industriais permanecerão em diretórios locais.

## 11. Requisitos funcionais

| Código | Requisito |
|--------|-----------|
| RF01 | Cadastro de clientes |
| RF02 | Cadastro de programas |
| RF03 | Consulta de programas |
| RF04 | Importação de ajustes |
| RF05 | Recuperação de versões |
| RF06 | Aprovação de versões |
| RF07 | Importação em lote |

## 12. Requisitos não funcionais

| Código | Requisito |
|--------|-----------|
| RNF01 | Autenticação e controle de acesso |
| RNF02 | Segurança e proteção dos dados |
| RNF03 | Desempenho e portabilidade |
| RNF04 | Usabilidade e acessibilidade |

## 13. Segurança e integridade

O projeto considera os seguintes princípios:

- Preservação dos arquivos originais.
- Validação dos arquivos importados.
- Prevenção de sobrescrita indevida.
- Isolamento de erros durante o processamento.
- Controle de acesso e permissões.
- Verificação de integridade por hash.
- Histórico de alterações.
- Backup dos arquivos e metadados.

Os mecanismos de autenticação, histórico completo e backup fazem parte da evolução planejada.

## 14. Prototipação

Foram planejadas três interfaces principais:

### Tela 1 - Consulta de programas

Pesquisa por cliente, código ou modelo, permitindo localizar programas industriais e acessar seu histórico.

### Tela 2 - Cadastro e importação

Cadastro de clientes e programas, armazenamento de arquivos originais e importação de programas ajustados.

### Tela 3 - Histórico e aprovação

Visualização das versões, identificação de programas aprovados e recuperação de arquivos anteriores.

Os protótipos representam a proposta visual e funcional do sistema.

## 15. Testes automatizados

O projeto utiliza a biblioteca unittest para testar os módulos implementados.

Para executar os testes:

```bash
python -B -m unittest discover -s tests -v
```

Os testes abrangem funcionalidades como:

- Localização de programas.
- Envio de arquivos.
- Identificação de retorno.
- Importação de ajustes.
- Processamento em lote.
- Cadastro de programas.
- Aprovação de programas.
- Detecção de dispositivos removíveis.

## 16. Plano de validação

A validação proposta será realizada com profissionais da empresa parceira, considerando as seguintes atividades:

| Atividade | Tempo esperado |
|-----------|----------------|
| Localizar um programa | Até 60 segundos |
| Simular a importação de um ajuste | Até 120 segundos |
| Identificar uma versão aprovada | Até 60 segundos |

Critérios de aceitação:

- Conclusão das três atividades sem ajuda direta.
- Cumprimento dos tempos estabelecidos.
- Satisfação mínima de 4 em uma escala de 1 a 5.
- Ausência de falhas críticas.

Os indicadores representam metas de validação, não resultados comprovados.

## 17. Roadmap

### Etapa 1 - Fundação

- [x] Estrutura inicial do projeto
- [x] Localização de programas
- [x] Envio de arquivos
- [x] Simulação de ajustes
- [x] Importação de programas
- [x] Processamento em lote

### Etapa 2 - Gerenciamento de programas

- [x] Cadastro seguro de programas
- [x] Aprovação manual
- [x] Detecção de dispositivos removíveis
- [ ] Integração completa com dispositivos USB

### Etapa 3 - Banco de dados

- [ ] Implementação do SQLite
- [ ] Integração com SQLAlchemy
- [ ] Cadastro de clientes
- [ ] Histórico de versões
- [ ] Controle de integridade

### Etapa 4 - Interface e segurança

- [ ] Implementação da API FastAPI
- [ ] Desenvolvimento das interfaces
- [ ] Autenticação
- [ ] Controle de permissões
- [ ] Backup e recuperação

### Etapa 5 - Validação industrial

- [ ] Testes de integração
- [ ] Validação com usuários
- [ ] Avaliação dos indicadores
- [ ] Melhorias de usabilidade
- [ ] Implantação em ambiente industrial

## 18. Sustentabilidade e impacto

O projeto está relacionado ao Objetivo de Desenvolvimento Sustentável 9 (ODS 9), Indústria, Inovação e Infraestrutura.

A proposta busca contribuir para a modernização dos processos industriais, redução de retrabalho e melhor aproveitamento dos recursos produtivos.

## 19. Privacidade dos dados

O repositório público utiliza dados e arquivos simulados.

Programas industriais reais, informações confidenciais de clientes e arquivos proprietários não devem ser publicados no GitHub.

## 20. Contexto acadêmico

- Curso: Análise e Desenvolvimento de Sistemas
- Instituição: Universidade Cruzeiro do Sul
- Disciplina: Projeto de Software
- Empresa parceira: Carol Tricot Ltda.
- Experiência Prática I e II

## 21. Status do projeto

Em desenvolvimento.

O projeto possui módulos iniciais implementados em Python e está evoluindo para uma aplicação com banco de dados relacional, interface web, controle de versões e rastreabilidade industrial.

## 22. Autor

Fernando Caruzo Bento

Profissional com mais de 20 anos de experiência na indústria têxtil, estudante de Análise e Desenvolvimento de Sistemas, em transição para a área de tecnologia e engenharia de dados.

GitHub:
https://github.com/fernandoPropositoTech

LinkedIn:
https://www.linkedin.com/in/fernando-caruzo-6131781bb/
meworks ou dependências externas.
