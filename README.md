# Detecção de força bruta em FTP, Web e SMB

**Desafio DIO · Kali Linux e Medusa**  
[Gustavo Vitor de Souza](https://github.com/GustavoVitorS) · Defesa Cibernética

| Ambiente | Eventos sintéticos | Alertas originais | Testes aprovados |
| --- | ---: | ---: | ---: |
| Debian 13 · Python 3.13.5 | 14 | 4 | 7 de 7 |

Como identificar uma sequência suspeita quando cada conta apresenta apenas uma falha? Este projeto compara duas formas de ler registros de autenticação. A primeira conta falhas por usuário. A segunda conta quantos usuários diferentes tiveram falhas a partir da mesma origem. A diferença aparece no cenário SMB.

**Escopo da entrega.** A atividade segue a alternativa de estudo documentado com exemplo de código. O programa lê 14 eventos fictícios de um arquivo local. Não houve configuração de VMs, execução do Medusa, enumeração de usuários ou validação de credenciais reais. As evidências são saídas do programa e dos testes automatizados.

## Contexto do laboratório proposto

No roteiro da DIO, o Kali Linux reúne ferramentas de auditoria, entre elas o Medusa, que automatiza verificações de autenticação. O Metasploitable 2 representa um servidor propositalmente vulnerável. O DVWA é uma aplicação web criada para estudar vulnerabilidades. Em um laboratório, a rede host-only do VirtualBox permite comunicação entre o host e as VMs. Uma rede interna do VirtualBox, por sua vez, conecta as VMs participantes sem incluir o host por padrão.

O recorte deste estudo começa nos registros que um defensor poderia receber. O CSV usa um formato didático comum aos três serviços. Os eventos WEB representam o cenário de formulário do DVWA e não reproduzem seu formato de log nativo.

## Como reproduzir no Debian

Com Python 3.9 ou mais recente, abra o terminal na pasta deste README. O projeto usa apenas a biblioteca padrão.

```bash
python3 analisar.py
python3 -m unittest -v
```

Compare a primeira saída com [alertas.txt](evidencias/alertas.txt). A segunda deve terminar com sete testes aprovados, como em [testes.txt](evidencias/testes.txt). O tempo de execução pode variar.

### Ambiente e estrutura no início da coleta

O terminal registrou Debian GNU/Linux 13 (trixie), kernel `6.12.122+deb13-amd64`, Python 3.13.5 e Git 2.47.3 em 29/12/2026.

![Versões do sistema e das ferramentas no Debian](images/01-ambiente.png)

A segunda captura registra a pasta quando só a primeira imagem havia sido salva. O pacote final inclui as seis capturas e o script de comparação temporal.

![Estrutura inicial do projeto no Debian](images/02-estrutura.png)

## Como o analisador decide

Cada linha de [eventos.csv](eventos.csv) informa hora no formato HH:MM:SS, serviço, IP de origem, identificador fictício da conta e resultado. O arquivo representa um único dia. Senhas e tokens ficam fora dos registros.

![As 14 linhas de dados do CSV com horários, serviços, origens, contas e resultados](images/03-eventos.png)

O [analisador](analisar.py) ordena as linhas por hora e mantém uma fila de falhas para cada par de serviço e origem. A janela móvel inclui os últimos 60 segundos, inclusive o instante exato do limite. Um sucesso não apaga o histórico recente.

| Regra | Quando há alerta | Pergunta para investigação |
| --- | --- | --- |
| Concentração | A conta chega a três falhas na janela | Há uma aplicação com credencial desatualizada? |
| Dispersão | A quarta conta distinta registra falha | A origem é uma estação individual ou um endereço compartilhado? |
| Sucesso após falhas | Ocorre um sucesso com pelo menos três falhas recentes na mesma conta | O usuário reconhece a sessão e o dispositivo? |

Os limiares foram escolhidos para ilustrar o comportamento em uma amostra pequena. O programa registra a passagem pelos limiares de falha e avalia cada sucesso separadamente.

## Resultados observados

A execução no Debian gerou **quatro alertas**. Dois pertencem à mesma sequência Web, porque a terceira falha e o sucesso seguinte acionam regras diferentes.

![Saída do analisador com um alerta FTP, dois Web e um SMB](images/04-alertas.png)

| Cenário | Sequência | Alertas | Interpretação |
| --- | --- | ---: | --- |
| FTP · u01 | Quatro falhas em 60 s | 1 | Às 09:00:40 ocorre a terceira falha. A quarta mantém a contagem acima do limite. |
| Web · u02 | Três falhas e um sucesso | 2 | O primeiro alerta ocorre às 09:02:30. Quinze segundos depois, a autenticação aceita gera outro alerta. |
| SMB · u03 a u06 | Uma falha por conta em 36 s | 1 | Às 09:04:36 a origem acumula quatro contas distintas. |
| Web · u07 | Uma falha e um sucesso | 0 | O caso de controle é compatível com um erro de digitação. |

**O que o caso SMB ensina?** Na força bruta concentrada, várias tentativas recaem sobre uma conta. No password spraying, uma mesma senha ou um pequeno conjunto de senhas é testado em várias contas. Se a análise considerasse apenas falhas por conta, o caso SMB passaria despercebido. Como o CSV não contém senhas, a dispersão é apenas um indício. Também não é possível concluir se alguém descobriu previamente quais usuários existem.

**O que o sucesso na Web comprova?** No conjunto fictício, o campo de resultado indica que a aplicação aceitou o login. Um usuário legítimo pode ter lembrado a senha na quarta tentativa. Para avaliar a hipótese de comprometimento, seria preciso conferir o dispositivo, a atividade posterior da sessão e o relato do titular. Um código HTTP 200 sozinho seria insuficiente, pois uma página de erro também pode retornar esse código.

## Prevenção e resposta

| Serviço | Medida prioritária | Como avaliar a medida |
| --- | --- | --- |
| FTP | Desativar o serviço se não for necessário. Quando viável, migrar para SFTP com chaves e restringir as origens permitidas. | Revisar a configuração e confirmar nos registros quais contas ainda dependem do FTP. |
| Web | Aplicar MFA e atrasos progressivos. Usar mensagens genéricas para reduzir a exposição de contas cadastradas. | Acompanhar falhas, sucessos posteriores e bloqueios indevidos de usuários legítimos. |
| SMB | Restringir o acesso aos segmentos necessários e bloquear exposição direta à internet. | Revisar regras de firewall e investigar origens com falhas em várias contas. |

A troca de protocolo protege o transporte, mas o controle de autenticação continua necessário. Bloqueios rígidos também podem impedir que usuários legítimos entrem. Antes de automatizar uma resposta, convém comparar alertas com o comportamento habitual do ambiente.

## Validação dos resultados

Os [sete testes automatizados](test_analisar.py) passaram em 0,003 s na execução registrada no Debian. Eles verificam a amostra, a contagem de contas distintas, a expiração, a ordenação e o limite inclusivo, a separação de origens e serviços, a rejeição de resultados inválidos e o sucesso após um único erro.

![Terminal do Debian com sete testes concluídos e resultado OK](images/05-testes.png)

## Por que o alerta SMB desapareceu?

A sexta captura registra a execução original, usada como referência para a comparação.

![Cenário original com quatro alertas antes da alteração temporal](images/06-experimento.png)

O [experimento](experimento.py) muda apenas o horário de u06 em memória. Para reproduzir os dois cenários sem editar o CSV, execute na raiz do projeto.

```bash
python3 experimento.py
```

A [saída completa da comparação](evidencias/experimento.txt) foi gerada durante a revisão do projeto.

| Cenário | Horário de u06 | Intervalo entre a primeira e a última falha SMB | FTP | Web | SMB | Total |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | 09:04:36 | 36 s | 1 | 2 | 1 | 4 |
| Experimental | 09:05:01 | 61 s | 1 | 2 | 0 | 3 |

A primeira falha SMB ocorreu às 09:04:00. Às 09:05:01, ela já estava fora da janela de 60 segundos. Restavam três contas distintas com falhas recentes, uma a menos que as quatro exigidas pela regra. Os dois cenários têm os mesmos 14 registros.

**Conclusão.** A contagem por origem revelou um padrão que a contagem por conta deixou passar. O experimento também mostrou como a escolha da janela afeta a interpretação dos mesmos dados. Em um ambiente real, seria útil comparar diferentes janelas e conferir se vários dispositivos compartilham o endereço de origem antes de decidir como responder.

## Referências

- [DIO — material do desafio sobre Medusa e Kali Linux](https://hermes.dio.me/files/assets/2dd3d3ad-b7e5-4325-8d1d-ddd8e7205fea.pdf)
- [OWASP — controles de autenticação](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP — registro de eventos e proteção de dados sensíveis](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Microsoft Learn — proteção do tráfego SMB](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-secure-traffic)
