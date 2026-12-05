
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
- Interface web local com dashboard, filtros por cliente e código, cadastro de originais, importação de ajustes e aprovação.
- Consulta e download do original, do ajuste atual e da cópia aprovada, quando disponíveis.

## 6. Funcionalidades planejadas

- Cadastro de clientes.
- Banco de dados relacional.
- Histórico completo de versões.
- Recuperação de versões anteriores.
- Consulta por modelo.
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

### Interface web local

- Python 3.12
- FastAPI
- Jinja2
- HTML
- CSS
- Uvicorn

## 8. Arquitetura

O MVP usa uma arquitetura monolítica com interface, regras de negócio e armazenamento em arquivos locais. SQLAlchemy e SQLite fazem parte da evolução planejada.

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
Arquivos locais do ambiente demonstrativo
```

A aplicação reutiliza os seguintes contratos Python. Os argumentos opcionais de caminho permitem apontar a interface para a área demonstrativa, mantendo os caminhos padrão dos módulos.

| Módulo | Entrada | Resultado |
|---|---|---|
| `program_finder.list_programs` | Repositório opcional | Percorre metadados dos originais. `find_program(código)` retorna a primeira correspondência ou `None`. |
| `program_registrar.register_program` | Ano, cliente, código e caminho do `.000` | Dicionário com status e caminhos. Publica o original sem sobrescrita. |
| `return_identifier.identify_return` | Nome do `.112`, repositório e área de retorno opcionais | Dicionário com status e correspondências pelo código. |
| `adjustment_importer.import_adjustment` | Nome do `.112`, caminhos opcionais e autorização de substituição | Dicionário com status e caminho do ajuste. |
| `program_approver.get_approval_status` e `approve_program` | Ano, cliente, código e repositório opcional | Dicionário com status e caminhos. A consulta compara o conteúdo e a aprovação publica a cópia do ajuste. |

A aplicação pode ser executada localmente sem conexão permanente com a internet. A configuração do Render publica uma demonstração isolada.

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

## 14. Interface local e demonstração

Na raiz do projeto, execute no Windows PowerShell com Python 3.12 ou superior:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.generate_demo_data
.\.venv\Scripts\python.exe -m uvicorn app.web:app --host 127.0.0.1 --port 8000 --workers 1
```

Abra [a interface local](http://127.0.0.1:8000). A interface usa `demo_data/repository` como armazenamento. O gerador cria arquivos de texto fictícios nessa área e disponibiliza arquivos para upload em `demo_data/uploads`. A pasta `demo_data` é ignorada pelo Git. Use apenas arquivos fictícios durante a demonstração.

1. Na tela **Programas**, confira os totais do repositório e pesquise por trecho do cliente ou código. Abra `DEMO-101` para ver um ajuste aprovado e `DEMO-202` para ver um ajuste pendente.
2. Em **Cadastro e importação**, cadastre `DEMO-404.000` com o código `DEMO-404`, um ano de quatro dígitos e um cliente fictício. Importe `DEMO-404.112`. O código do ajuste deve corresponder a um único original no repositório. O limite por arquivo é de 16 MiB.
3. Na consulta de `DEMO-404`, baixe o original e o ajuste. Marque a confirmação e clique em **Aprovar ajuste**. A aprovação mantém o original e publica uma cópia do ajuste. Quando um ajuste diferente é importado com autorização de substituição, a cópia aprovada anterior fica disponível até nova aprovação.

Para demonstrar a acessibilidade, use Tab e Shift+Tab para percorrer menus e formulários, observe o foco e ative **Alto contraste** pelo teclado. Navegue para outra tela para verificar a persistência da preferência. Ajuste o zoom do navegador para 200% e repita a pesquisa, o cadastro e a aprovação. Os estados são indicados por texto.

## 15. Testes automatizados

O projeto utiliza a biblioteca unittest para testar os módulos implementados.

Em um ambiente Python com as dependências de desenvolvimento, execute:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m coverage run --source=app -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m --fail-under=90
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
- Rotas web, fluxo de aprovação e validação de uploads.
- Saúde, autenticação, origem, limites de requisição e reinicialização do ambiente em nuvem.

O CI executa a suíte em Windows e Ubuntu com Python 3.12.

### Experiência Prática IV — Publicação no Render

1. Após revisar as alterações e os resultados do CI, registre os arquivos do MVP e desta etapa no Git e envie a branch escolhida para o GitHub. Confirme que `render.yaml`, os templates, `app/static/style.css` e `app/static/contrast.js` fazem parte da revisão publicada.
2. No painel do Render, crie um **Blueprint**, conecte o repositório e selecione a branch e o `render.yaml` na raiz. Confirme o plano Free, informe `SHIMA_DEMO_PASSWORD` com uma senha aleatória de pelo menos 24 caracteres e aplique a configuração. Guarde a senha fora do Git. Use o endereço HTTPS padrão `onrender.com` informado pelo Render. [Documentação de Blueprints](https://render.com/docs/infrastructure-as-code)
3. O serviço usa Python 3.12, instala `requirements.txt` e executa Uvicorn com um processo na porta `$PORT`. Os deploys automáticos ficam desativados. Use **Manual Deploy** no painel para publicar uma revisão posterior. [Referência de Blueprint](https://render.com/docs/blueprint-spec)
4. Abra `/health` no endereço do serviço. A resposta saudável é HTTP 200 com `{"status":"ok"}`. Em execução na nuvem, a ausência do diretório demonstrativo gera 503. Falhas na criação da base impedem a inicialização. Em **Logs**, acompanhe método, rota, código HTTP e tempo até o início da resposta, além das falhas de armazenamento. O log da aplicação omite parâmetros de busca, credenciais e conteúdo dos uploads. [Verificações de saúde do Render](https://render.com/docs/health-checks)
5. Abra a interface e autentique-se com o usuário `demo` e a senha configurada. Verifique o alto contraste e o fluxo completo de cadastro, importação e aprovação com `DEMO-404.000` e `DEMO-404.112` do gerador local. Selecione **Cliente Fictício** no cadastro. Para demonstrar a substituição e nova aprovação, importe o arquivo de `demo_data/uploads/novo_ajuste/DEMO-404.112`.

**Segurança da demonstração.** A autenticação HTTP Basic sobre HTTPS protege telas, downloads e alterações. Os formulários exigem a origem HTTPS exata do serviço e os uploads em nuvem aceitam apenas bytes correspondentes aos arquivos fictícios do gerador, com códigos `DEMO-000` a `DEMO-999` e clientes da lista. O corpo de uma solicitação em nuvem é limitado a 8 KiB. No modo local, o limite por arquivo permanece em 16 MiB. As rotas de arquivo validam os nomes, restringem a seleção a tipos conhecidos e rejeitam caminhos redirecionados por links. A aprovação exige confirmação e verifica o hash do ajuste atual.

**Persistência.** O plano demonstrativo cria um repositório temporário novo com os exemplos fictícios a cada inicialização. Cadastros, ajustes e aprovações são compartilhados durante a execução e perdidos em reinícios, suspensão ou novos deploys. O plano Free pode suspender o serviço por inatividade, com atraso no próximo acesso. Para uma evolução com persistência, arquivos poderiam ficar em armazenamento de objetos ou em um disco persistente de plano pago, e os metadados em um banco. Essas opções exigem outra configuração e não fazem parte deste Blueprint. [Sistema de arquivos no Render](https://render.com/docs/faq) · [Discos persistentes](https://render.com/docs/disks)

**Limitações.** A credencial compartilhada concede as mesmas operações a todos os participantes. A demonstração ainda carece de contas individuais, permissões por função, trilha de auditoria, backup e limitação por usuário. Os nomes têm correspondência exata e o sistema de arquivos Linux diferencia maiúsculas de minúsculas. A publicação atômica usa links físicos entre arquivos na mesma pasta e requer suporte do sistema de arquivos. Os módulos de USB físico continuam específicos do Windows e ficam fora do fluxo web.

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

- [x] Implementação das rotas FastAPI do MVP
- [x] Desenvolvimento das interfaces do MVP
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

Na demonstração acadêmica, o fluxo digital de localização e aprovação e os recursos de acessibilidade ilustram a modernização inclusiva dos processos em relação à meta 9.4. O MVP ainda não mede ganhos de eficiência no ambiente industrial.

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

O MVP web local está implementado e a demonstração tem configuração para publicação no Render. Banco de dados relacional, contas individuais, permissões por função, histórico e recuperação de versões, backup e integração web com USB e importação em lote permanecem planejados.

## 22. Autor

Fernando Caruzo Bento

Profissional com mais de 20 anos de experiência na indústria têxtil, estudante de Análise e Desenvolvimento de Sistemas, em transição para a área de tecnologia e engenharia de dados.

GitHub:
https://github.com/fernandoPropositoTech

LinkedIn:
https://www.linkedin.com/in/fernando-caruzo-6131781bb/
