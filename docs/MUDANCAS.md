# O que mudou e o que melhorou

Resumo das alterações feitas no projeto de irrigação desde a versão offline (commit `4491bab`) até a versão final.

## Visão geral

| Antes | Agora |
|---|---|
| ESP32 só com rede própria, sem internet | Rede própria + conexão ao Wi-Fi do local |
| Relógio ajustado à mão a cada vez que ligava | Hora obtida sozinha pela internet (NTP) |
| Histórico gravado na memória do ESP32 | Histórico enviado para uma planilha do Google |
| Endereço do site precisava ser descoberto pelo monitor serial | Endereço mostrado em uma tela LCD |
| Painel e planilha com termos em inglês e sem acentos | Tudo em português |

## 1. Versão simplificada (pedido do professor)

- **Wi-Fi do local:** o ESP32 continua criando a rede `Irrigacao-Comunitaria` e, ao mesmo tempo, se conecta ao Wi-Fi do local.
- **Relógio automático:** a hora vem da internet. Enquanto o relógio não sincroniza, os horários programados ficam suspensos, para não irrigar na hora errada.
- **Histórico na planilha:** cada irrigação, bloqueio ou parada de emergência é enviado ao Google Sheets. Se a internet cair, até 32 eventos esperam na fila para reenvio (a fila se perde se o ESP32 reiniciar).
- **Páginas:** `/status` é a tela simples (irrigar, parar, última irrigação) e `/remote` é o painel completo (estado, histórico, horários e durações).
- **Configuração:** durações em minutos e segundos, duração separada para a irrigação manual e 3 horários programáveis em vez de 2.

## 2. Tela LCD com o endereço do site

O IP que o roteador dá ao ESP32 pode mudar, então o endereço passou a aparecer em uma tela LCD 16x2 (com adaptador I2C).

- **Ao ligar:** mostra `Conectando ao Wi-Fi...`.
- **Conectado:** mostra `Site (Wi-Fi):` e o IP. Basta digitar esse IP no navegador para abrir o painel.
- **IP mudou ou reconectou:** a tela é atualizada sozinha.
- **Sem Wi-Fi:** mostra o endereço da rede própria do ESP32 (`192.168.4.1`).
- **Sem tela conectada:** o sistema funciona normalmente sem ela.

Ligação: `GND → GND`, `VCC → VIN (5V)`, `SDA → GPIO21`, `SCL → GPIO22`.

Esta tela é temporária. Quando houver uma tela gráfica, o texto será trocado por um QR code com o mesmo endereço; a parte que detecta a mudança de IP já está pronta e será reaproveitada.

## 3. Planilha em português

O script do Google Sheets (`docs/GoogleSheets.gs`) foi reescrito.

- **Cabeçalhos traduzidos:** `Data/Hora`, `Timestamp (Unix)`, `Irrigou`, `Duração`, `Duração (s)`, `Motivo`, `ID do evento`, `ID do dispositivo`.
- **Coluna Irrigou:** `Sim` (verde) ou `Não` (amarelo), no lugar de `TRUE`/`FALSE`.
- **Coluna Motivo por extenso:**

  | Antes | Agora |
  |---|---|
  | `SCHEDULE` | Horário programado |
  | `MANUAL` | Manual |
  | `BLOCKED_COOLDOWN` | Bloqueado (intervalo mínimo) |
  | `BLOCKED_DAILY_BUDGET` | Bloqueado (limite diário) |
  | `EMERGENCY_STOP` | Parada de emergência |
  | `SKIPPED` | Ignorado |

- **Registros antigos:** convertidos automaticamente, uma única vez, na primeira solicitação recebida pela nova versão do script.
- **Aba PAINEL:** ganhou a linha "Tentativas bloqueadas hoje" e bordas na tabela de resumo.
- **Mensagens de erro:** em português (por exemplo, "Não autorizado").
- **Mais leve:** o script deixou de regravar o cabeçalho a cada consulta e passou a ler as propriedades uma vez só por solicitação.

## 4. Problemas corrigidos no painel e no firmware

- **Histórico vazio no `/remote`:** a tabela não aparecia quando havia registros, por um erro no código da página. Corrigido.
- **Motivos em inglês no painel:** agora aparecem os mesmos textos da planilha.
- **Limite diário de água:** zerava às 21h (horário de Brasília). Agora zera à meia-noite.
- **Ordem dos registros:** um evento cujo envio falhava podia ser gravado fora de ordem. Agora a ordem é mantida.
- **Data errada antes de sincronizar:** a tela `/status` mostrava uma data de 1970. Agora mostra "Aguardando sincronização".

## 5. Uso mais fluido

- **Histórico mais rápido:** a planilha é relida logo após cada evento, em vez de esperar até 30 segundos, e as páginas se atualizam a cada 5 segundos.
- **Válvula ao vivo no `/remote`:** o estado e o tempo restante mudam sozinhos, sem recarregar a página.
- **Confirmação ao salvar:** aparece o aviso "Configuração salva." depois de salvar horários ou durações.
- **Textos com acentos:** "Irrigação", "Válvula", "Duração", "Histórico" etc.
- **Termos mais claros:** "Slot 0 ativo" virou "Horário 1 ativo".

## 6. Segurança das credenciais

O repositório no GitHub é público, então a senha do Wi-Fi e o token da planilha saíram do código versionado.

- Ficam em `include/CloudConfig.h`, que não vai para o GitHub.
- `include/CloudConfig.example.h` é o modelo: quem baixar o projeto copia esse arquivo para `include/CloudConfig.h` e preenche os valores antes de compilar.

## O que foi testado

| Item | Situação |
|---|---|
| Tela LCD mostrando o IP | Testado no ESP32 real |
| Firmware compila sem erros | Verificado |
| Firmware novo com a válvula física (relé no GPIO2) | Testado e funcionando |
| Acionamento com transistor e válvula | Testado e funcionando (informado pelo Gabriel em 30/11/2026) |
| Páginas `/status` e `/remote` | Testadas com dados simulados e no ESP32 real |
| Script da planilha | Testado com uma planilha simulada, fora do Google |

## 7. Versão final (contribuições do colega)

- **`copy_cloud_config.py`:** se `include/CloudConfig.h` não existir, a build cria o arquivo a partir do modelo. Basta editar o arquivo gerado com o Wi-Fi e a planilha.
- **Versões das bibliotecas fixadas** no `platformio.ini`, para a build não quebrar num computador novo.
- **Diagramas do sistema** (arquitetura, execução, estados da irrigação e casos de uso) em `docs/diagramas_sistema.pdf`, com o fonte em LaTeX.

## 8. Acionamento da válvula por transistor

O relé avulso ligado direto no GPIO atracava fraco. Agora o GPIO2 aciona um transistor BC337, que liga a bobina do relé; a válvula de 12 V tem fonte separada. O pino no código continua o mesmo (`VALVE_PIN = 2`). O circuito de referência está em [montagem_protoboard.png](montagem_protoboard.png) e a descrição das ligações, no README.

**Aviso sobre o orçamento diário:** ao abrir a válvula, o firmware soma a duração programada (limitada ao teto), não o tempo realmente aberto. A parada de emergência não devolve o restante. O contador fica na RAM e zera ao reiniciar e à meia-noite.

## Situação atual

Software e eletrônica concluídos. Falta só a montagem física e a instalação hidráulica na horta. Além disso, falta imprimir a caixa do circuito.

Melhorias possíveis no futuro (fora do escopo atual):

- **QR code:** trocar a tela LCD por uma tela gráfica com QR code do endereço.
- **Senha nas páginas:** hoje qualquer pessoa no Wi-Fi do local consegue configurar e irrigar.
- **Conversor de nível lógico** entre a tela LCD (5V) e o ESP32 (3,3V).

## Como atualizar

1. **ESP32:** baixar o código, criar `include/CloudConfig.h` a partir do modelo e gravar com `pio run -t upload`.
2. **Planilha:** fazer uma cópia de segurança, colar o conteúdo de `docs/GoogleSheets.gs` no Apps Script e publicar em **Implantar > Gerenciar implantações > Editar > Nova versão**.
3. **Conferir:** provocar uma irrigação manual e verificar a linha nova na aba `REGISTROS` e a tabela de histórico no `/remote`.
