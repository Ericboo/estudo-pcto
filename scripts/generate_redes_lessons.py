#!/usr/bin/env python3
"""
Gera as 8 Aulas do Zero (texto didático + áudio MP3 com voz neural pt-BR-AntonioNeural)
para a matéria 'redes' e atualiza src/data/seedData.json com lessonMarkdown e audioPath.
"""

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
SEED_PATH = ROOT / "src" / "data" / "seedData.json"
AUDIO_DIR = ROOT / "public" / "audio" / "redes"
VOICE = "pt-BR-AntonioNeural"

LESSONS = {
    "rd-sec-01": {
        "lessonMarkdown": """### 🎓 Aula 1 — Começando do Absoluto Zero: Como uma Rede Funciona

Antes de qualquer sigla ou tabela de prova, vamos construir a imagem mental certa. **O que é uma rede de computadores?** É simplesmente um conjunto de dispositivos ligados entre si para trocar mensagens. E **o que é um protocolo?** É o **idioma e as regras de educação** combinados entre esses dispositivos (quem fala primeiro, em que formato a mensagem vai, como confirmar que chegou).

---

### 1. Por que existem "Camadas" (OSI e TCP/IP)?
Imagine enviar um **documento confidencial pelos Correios** para outro estado:
1. Você escreve a carta (**Aplicação**).
2. Coloca num formato legível ou traduz/criptografa (**Apresentação**).
3. Abre um protocolo de atendimento com o destinatário (**Sessão**).
4. Divide em envelopes numerados ("parte 1 de 3, 2 de 3...") e pede Aviso de Recebimento (**Transporte**).
5. Escreve o endereço completo de rua, cidade e CEP (**Rede**).
6. O caminhão dos Correios entrega de um centro de distribuição até o próximo posto vizinho usando a placa da van (**Enlace**).
7. A estrada de asfalto por onde a van roda (**Física**).

Dividir a comunicação em **camadas** serve para que cada equipe faça só a sua parte sem precisar saber como as outras funcionam. Se trocar o cabo de cobre por Wi-Fi (camada 1), o navegador web (camada 7) nem percebe!

- **Modelo OSI (7 camadas):** é o modelo teórico de referência (o "mapa didático"). De baixo pra cima: **Física → Enlace → Rede → Transporte → Sessão → Apresentação → Aplicação**.
- **Modelo TCP/IP (4 ou 5 camadas):** é o modelo usado de verdade na Internet. Ele junta Sessão + Apresentação + Aplicação em uma só (**Aplicação**). Dependendo do autor, pode juntar Física + Enlace em **Acesso à Rede** (4 camadas) ou manter separadas (5 camadas). **Na PF 2021, o Cebraspe cobrou a versão de 5 camadas** — que compartilha exatamente Física, Enlace, Rede, Transporte e Aplicação com o OSI.

---

### 2. O que é Encapsulamento e o que é PDU?
Quando você manda uma mensagem no WhatsApp, ela desce da Camada 7 até a Camada 1. A cada camada por onde passa, ela ganha um **"envelope" (cabeçalho)** com informações daquela camada. Isso é **encapsular** (envelopar). Quando chega no destino, o computador vai abrindo envelope por envelope de baixo pra cima (**desencapsular**).

**PDU** (*Protocol Data Unit*) é apenas o **apelido que a mensagem recebe em cada camada** depois de ganhar o envelope daquela etapa:
- Na **Aplicação (L7–L5):** chamamos de **Dados / Mensagem**.
- Na **Transporte (L4):** ganhou etiqueta de porta (TCP/UDP) → vira **Segmento** (no TCP) ou **Datagrama** (no UDP).
- Na **Rede (L3):** ganhou endereço IP → vira **Pacote**.
- No **Enlace (L2):** ganhou endereço físico MAC na frente e um verificador de erro atrás → vira **Quadro (Frame)**.
- Na **Física (L1):** vira zeros e uns elétricos ou luz → **Bits**.

---

### 3. O que é COLISÃO, o que é BROADCAST e o que significa SEGMENTAR?
Aqui é onde a maioria trava na faculdade porque ninguém explica as palavras antes da tabela. Vamos traduzir:

- **O que é COLISÃO?**
  Imagine uma sala onde todo mundo está ligado no **mesmo fio** (ou no mesmo rádio walkie-talkie). Se duas pessoas apertarem o botão e falarem **ao mesmo tempo**, os sinais elétricos se misturam no cabo e viram ruído incompreensível. **Isso é uma colisão!** Os dois precisam parar, esperar um tempo aleatório e tentar falar de novo.
- **O que é DOMÍNIO DE COLISÃO?**
  É o **grupo de computadores que disputam o mesmo fio/canal** — ou seja, se dois deles falarem ao mesmo tempo, dá colisão. Quanto maior o domínio de colisão, mais lenta e congestionada fica a rede.
- **O que é BROADCAST?**
  É **gritar no megafone para TODO MUNDO da sala ouvir** ao mesmo tempo (por exemplo: *"Ei, quem aqui tem o IP 192.168.0.10?"*). Todos os computadores daquela rede recebem e precisam parar o que estão fazendo para ler aquela mensagem.
- **O que é DOMÍNIO DE BROADCAST?**
  É o **alcance desse megafone** — o conjunto de computadores que recebem um grito de broadcast.
- **O que significa SEGMENTAR?**
  **Segmentar = dividir, separar, isolar em salas menores.** Quando dizemos que um equipamento *segmenta domínios de colisão*, significa que ele **cria uma "linha telefônica privativa" para cada porta**, impedindo que o cabo de um computador trombe com o do outro!

---

### 4. Agora sim: Hub × Switch × Roteador (fica óbvio!)
- **Hub / Repetidor (Camada 1 — Física):** é um equipamento "burro" (um benjamim elétrico). Tudo que entra numa porta, ele grita para **todas as outras portas** ao mesmo tempo.
  - Resultado: **NÃO segmenta colisão** (todo mundo disputa o mesmo canal) e **NÃO segmenta broadcast** (todo mundo ouve o megafone).
- **Switch L2 / Bridge (Camada 2 — Enlace):** é um telefonista inteligente. Ele aprende o endereço físico (**MAC**) de cada computador conectado em cada porta (guarda numa agenda chamada **tabela CAM**). Quando o PC 1 fala com o PC 2, o switch entrega **só na porta do PC 2**!
  - Resultado: **SEGMENTA domínios de colisão** (cada porta tem sua pista exclusiva!). **MAS** quando alguém manda um **broadcast** ("para todos!"), o switch obedece e repassa para todas as portas — ou seja, **NÃO segmenta broadcast** por padrão *(só se você criar **VLANs**, que são salas virtuais)*.
- **Roteador (Camada 3 — Rede):** é a **fronteira entre redes diferentes** (por exemplo, entre sua casa e a Internet). Ele trabalha com endereços **IP** e **bloqueia broadcasts** — um grito dentro da sua casa não vaza para a rede da operadora!
  - Resultado: **SEGMENTA colisão E SEGMENTA broadcast**!

---

### 5. LAN × WAN e Cliente-Servidor × P2P
- **LAN (Local Area Network):** rede local (sua casa, um escritório, um prédio). ⚠️ Ter uma LAN **não** obriga estar conectado à Internet!
- **WAN (Wide Area Network):** rede de longa distância que interliga cidades/países (como a Internet).
- **Cliente-Servidor:** um computador central poderoso (servidor) fornece o serviço e os outros (clientes) só pedem.
- **P2P (Peer-to-Peer):** sem chefe central obrigatório — cada computador da rede atua ao mesmo tempo como **cliente e servidor** (baixa e compartilha diretamente com os outros, como em redes torrent).""",
        "audioScript": """Fala, Eric! Bem-vindo à primeira aula do zero de Redes de Computadores. Esquece aquela aula confusa da faculdade; vamos construir tudo com imagens simples do dia a dia antes de cair nas pegadinhas de prova.

Primeiro: o que é uma rede de computadores? É só um conjunto de máquinas conectadas para trocar mensagens. E o que é um protocolo? É o idioma e o conjunto de regras combinadas entre essas máquinas: quem começa falando, como a mensagem é formatada e como avisar que ela chegou.

Por que Redes é dividida em camadas, como o Modelo O S I e o T C P barra I P? Pensa em mandar um contrato importante pelos Correios para outra cidade. Você escreve a carta: isso é a camada de Aplicação. Se precisa traduzir ou criptografar o texto para ninguém ler no caminho: camada de Apresentação. Abrir e manter o atendimento aberto com o destinatário: camada de Sessão. Dividir o contrato em três envelopes numerados e pedir Aviso de Recebimento para ter certeza de que nada sumiu: camada de Transporte. Colocar o endereço completo com rua, cidade e CEP para o carteiro achar o destino no mapa: camada de Rede. A van dos Correios levando o pacote de um galpão para o galpão vizinho: camada de Enlace. E o asfalto da estrada por onde a van anda: camada Física.

Percebe a genialidade das camadas? Cada camada faz só o seu trabalho. Se você troca o cabo de rede por Wi-Fi, na camada física, o seu navegador na camada de aplicação nem fica sabendo.

O Modelo O S I é o mapa teórico de sete camadas. De baixo para cima: Física, Enlace, Rede, Transporte, Sessão, Apresentação e Aplicação. Já o T C P barra I P é o modelo usado na prática na Internet. Ele junta Sessão, Apresentação e Aplicação em uma única camada de Aplicação. Alguns autores também juntam Física e Enlace numa só chamada Acesso à Rede, ficando com quatro camadas; outros deixam Física e Enlace separadas, ficando com cinco camadas. Na prova da Polícia Federal de dois mil e vinte e um, o Cebraspe cobrou a versão de cinco camadas, dizendo que O S I e T C P barra I P têm cinco camadas em comum: Física, Enlace, Rede, Transporte e Aplicação. Gabarito certo!

Agora vamos desmistificar duas palavras que assustam quem está começando: Encapsulamento e P D U.
Quando você envia uma mensagem, ela vai descendo da camada sete até a camada um. Em cada camada, o computador coloca a mensagem dentro de um novo envelope, chamado de cabeçalho, com as informações daquela camada. Esse ato de envelopar uma camada dentro da outra se chama encapsulamento. Quando chega no destino, o computador vai rasgando um envelope de cada vez, de baixo para cima: é o desencapsulamento.
E P D U é só o nome que esse pacote de dados ganha em cada camada! Na aplicação chamamos de Dados. Quando ganha o envelope da camada quatro, de transporte, vira Segmento no T C P, ou Datagrama no U D P. Quando ganha o endereço I P na camada três, vira Pacote. Quando ganha o endereço físico MAC na camada dois, vira Quadro, ou Frame. E na camada um, vira sinal elétrico ou luz: são os Bits.

Agora, o ponto que você pediu para explicar tim-tim por tim-tim: o que é colisão, o que é broadcast e o que significa segmentar?
Vamos lá! O que é colisão? Imagina uma sala onde todo mundo está plugado no mesmo fio elétrico, como num rádio walkie-talkie antigo. Se duas pessoas falarem ao mesmo tempo, os sinais elétricos batem um no outro dentro do cabo e viram só chiado inútil. Isso é uma colisão! Os dois computadores precisam parar, esperar um tempinho aleatório e tentar transmitir de novo.
Logo, Domínio de Colisão é o grupo de computadores que compartilham o mesmo canal de disputa — ou seja, quem pode trombar sinal com quem.

E o que é Broadcast? Broadcast é pegar um megafone e gritar uma mensagem para todo mundo da sala ouvir ao mesmo tempo. Por exemplo: "Atenção todo mundo, quem aqui está usando o endereço I P tal?". Todos os computadores daquele grupo recebem e têm que processar esse grito. Domínio de Broadcast é justamente até onde o som desse megafone alcança.

E o que significa a palavra segmentar? Segmentar é simplesmente dividir, separar em compartimentos isolados. Quando um equipamento segmenta domínios de colisão, quer dizer que ele dá uma pista exclusiva para cada porta, evitando que o tráfego de um cabo colida com o do outro.

Com isso claro, olha como fica fácil diferenciar Hub, Switch e Roteador:
Primeiro, o Hub, que trabalha na camada um, física. Ele é só um multiplicador elétrico burro. O sinal entra numa porta e ele repete para todas as outras ao mesmo tempo. Então o Hub não segmenta colisão — todo mundo disputa o mesmo meio — e não segmenta broadcast.
Segundo, o Switch de camada dois, enlace. Ele é inteligente: lê o endereço físico MAC de cada placa de rede e anota em qual porta cada máquina está ligada, numa tabelinha chamada tabela CAM. Quando o computador A envia algo para o computador B, o switch manda o sinal exclusivamente pela porta do B. Por isso, o Switch segmenta domínios de colisão: cada porta vira uma pista própria. Porém, quando chega uma mensagem de broadcast, endereçada para todo mundo, o switch entrega em todas as portas! Logo, por padrão, o Switch NÃO segmenta domínio de broadcast — a não ser que você configure V L A Ns, que são divisões virtuais que veremos na próxima aula.
Terceiro, o Roteador, que trabalha na camada três, rede. Ele liga redes diferentes usando endereços I P e funciona como uma parede acústica para o megafone: broadcast de uma rede não atravessa um roteador. Por isso, o Roteador segmenta tanto domínios de colisão quanto domínios de broadcast!

Para fechar a aula um: L A N é a rede local, restrita a um prédio ou escritório, e não precisa estar ligada à Internet para existir — pegadinha que caiu na Polícia Federal em dois mil e vinte e um. Já W A N é uma rede de longa distância entre cidades e países. E na arquitetura Peer-to-Peer pura, diferente de Cliente-Servidor, cada computador atua ao mesmo tempo como cliente e como servidor, sem precisar de um servidor central mandando em tudo.

Agora você já pode dar uma olhada rápida na tabela do Caderno Rápido desta seção — você vai ver que tudo nela agora faz sentido! Até a aula dois.""",
    },
    "rd-sec-02": {
        "lessonMarkdown": """### 🎓 Aula 2 — Cabos, Placa de Rede (MAC), Ethernet, VLAN e Wi-Fi

Na Aula 1 você entendeu que a **Camada 1 (Física)** é a estrada e a **Camada 2 (Enlace)** é a entrega entre vizinhos diretos dentro da mesma rede local. Agora vamos abrir essas duas camadas do zero!

---

### 1. Como o sinal viaja? (Cabos e Fibra Óptica)
- **Cabo de Par Trançado (o cabo azul de rede com ponta RJ-45):** dentro dele existem 8 fios fininhos enrolados aos pares. **Por que são trançados?** Porque eletricidade passando num fio gera campo magnético que atrapalha o fio do lado (chamado de **crosstalk** / diafonia). Trançar os fios cancela boa parte dessa interferência!
  - **UTP** (*Unshielded*): **sem** blindagem metálica (mais barato e comum).
  - **STP** (*Shielded*): **com** blindagem metálica extra para ambientes com muito ruído elétrico.
  - Limite prático de distância do cabo de cobre Ethernet: **100 metros**. Depois disso o sinal enfraquece demais.
- **Fibra Óptica:** em vez de eletricidade em cobre, envia **pulsos de luz** por um fio finíssimo de vidro. Como é luz e não eletricidade, a fibra é **100% imune a interferência eletromagnética**!
  - **Monomodo (SMF):** núcleo super fino, usa **laser**, a luz vai em linha reta quase sem quicar → alcança **dezenas de quilômetros** (mas é mais cara). *Macete: **M**onomodo = **M**uito longe.*
  - **Multimodo (MMF):** núcleo mais largo, usa **LED**, vários feixes de luz vão refletindo pelas paredes → usada em **curtas distâncias** (dentro de prédios/datacenters), mais barata.

---

### 2. Endereço MAC × IP e o protocolo ARP
Todo dispositivo de rede tem **dois endereços**:
- O **IP** é como o seu **endereço postal** (se você leva o notebook de casa para o trabalho, seu IP muda).
- O **MAC** é como o seu **CPF / RG gravado de fábrica na placa de rede** (48 bits em hexadecimal, tipo `AA:BB:CC:11:22:33`). Os 24 primeiros bits identificam o fabricante (**OUI**) e os 24 últimos são o número de série da placa.

**Problema prático:** dentro da rede local (Switch L2), o switch só entende **MAC**. Mas você quer mandar um dado para o **IP** `192.168.0.15`. Como seu computador descobre qual é o MAC do dono desse IP?
- Ele usa o protocolo **ARP** (*Address Resolution Protocol*): seu computador grita em **broadcast** (para toda a rede local): *"Ei! Quem é o 192.168.0.15? Me passa seu MAC!"*. Só o dono daquele IP responde diretamente (**unicast**): *"Sou eu, meu MAC é tal!"*. Seu PC anota isso na memória (**cache ARP**) para não precisar perguntar toda hora.

---

### 3. Como evitar trombadas? CSMA/CD (cabo) × CSMA/CA (Wi-Fi)
Lembra da **colisão** da Aula 1? Para os computadores não falarem todos ao mesmo tempo, existem regras de trânsito:

- **Ethernet cabeada (padrão IEEE 802.3) → CSMA/CD (*Collision Detection* — Detecção de Colisão):**
  1. Escuta o cabo para ver se está livre (*Carrier Sense*).
  2. Se estiver livre, transmite.
  3. Se dois transmitirem juntos e der colisão, eles **detectam a trombada**, mandam um sinal de alerta (*jam*) e cada um sorteia um tempo aleatório para tentar de novo (*backoff*).
  - *(Obs.: em switches modernos Full-Duplex, cada fio só vai ou só volta, então não há colisão e o CSMA/CD nem precisa agir.)*
- **Wi-Fi (padrão IEEE 802.11) → CSMA/CA (*Collision Avoidance* — Prevenção de Colisão):**
  - **Por que o Wi-Fi não usa CD (detecção)?** Porque no ar o seu sinal saindo da antena é tão forte que "ensurdece" seu próprio receptor — você não consegue ouvir uma colisão enquanto transmite! Além disso, existe o **problema do nó oculto**: o notebook A e o notebook C estão longe um do outro e não se ouvem, mas ambos falam com o roteador B no meio e os sinais deles colidem lá no roteador.
  - Por isso o Wi-Fi **evita** colisões antes de acontecer: espera o ar ficar livre + um tempo aleatório, exige confirmação (**ACK**) de cada quadro recebido, e pode usar um aviso prévio (**RTS/CTS** = *"posso falar?"* / *"pode falar, resto da sala faz silêncio!"*).

---

### 4. O que é VLAN (802.1Q) e o que é STP?
- **VLAN (Virtual LAN — padrão IEEE 802.1Q):** imagine um prédio policial com 1 único switch físico de 48 portas, onde estão plugados o pessoal da **Perícia** e o pessoal da **Recepção**. Você não quer que o tráfego/broadcast da Recepção se misture com o da Perícia. Em vez de comprar 2 switches físicos separados, você divide o mesmo switch **logicamente** em duas "salas virtuais" (VLAN 10 e VLAN 20)!
  - Como os switches sabem a qual VLAN pertence cada quadro quando atravessam cabos entre switches? O padrão **802.1Q** cola uma **etiqueta (tag) de 4 bytes** no cabeçalho do quadro Ethernet com o número da VLAN.
  - Grande efeito em prova: **VLAN cria domínios de broadcast separados** dentro do mesmo switch!
- **STP (Spanning Tree Protocol — IEEE 802.1D):** se você ligar dois cabos entre switches para ter backup caso um cabo rompa, cria um **ciclo fechado (loop)**. Se alguém mandar um broadcast, esse quadro fica girando em círculo infinito multiplicando-se até derrubar toda a rede (**tempestade de broadcast**). O **STP** resolve isso automaticamente: ele detecta o ciclo e **bloqueia logicamente uma porta redundante**, deixando-a de reserva — se o cabo principal cair, o STP religa o reserva na hora!

---

### 5. Evolução do Wi-Fi e Segurança Wireless
- **Padrões 802.11:** `n` (Wi-Fi 4 — trouxe MIMO, várias antenas), `ac` (Wi-Fi 5 — só 5 GHz), `ax` (Wi-Fi 6/6E — OFDMA, ideal para locais lotados, 6E liberou faixa de 6 GHz), `be` (Wi-Fi 7 — altíssima velocidade).
- **Segurança da senha do Wi-Fi:** **WEP** (antigo e quebrado em minutos) → **WPA** (quebrado/obsoleto) → **WPA2** (AES, seguro e padrão há anos) → **WPA3** (mais moderno: usa **SAE**, protege contra ataque de força bruta offline mesmo se a senha não for gigante).""",
        "audioScript": """Fala, Eric! Vamos para a Aula dois: Camada Física, Enlace, Ethernet, V L A N e Wi-Fi — tudo mastigado do zero.

Começando pela estrada física por onde os bits viajam. O cabo de rede mais comum é o Par Trançado, aquele cabo com conector R J quarenta e cinco. Dentro dele existem oito fiozinhos enrolados dois a dois. Por que eles são enrolados? Porque quando passa corrente elétrica num fio, ela cria interferência eletromagnética no fio vizinho — um fenômeno chamado crosstalk. Enrolar os pares faz essas interferências se cancelarem! Se o cabo não tem blindagem metálica extra, chamamos de U T P. Se tem blindagem metálica, é S T P. E o limite padrão desse cabo de cobre é de cem metros; passou disso, o sinal perde força.

Já a Fibra Óptica não usa eletricidade, usa pulsos de luz dentro de um fio de vidro. Como luz não sofre com campos elétricos, a fibra é imune a interferência eletromagnética. Existem dois tipos que caem em prova: a Fibra Monomodo, que tem núcleo bem fininho, usa laser e alcança dezenas de quilômetros — guarda o macete: Monomodo é Muito longe. E a Fibra Multimodo, com núcleo mais largo e luz de LED, usada em distâncias curtas dentro de prédios e datacenters, sendo mais barata.

Agora vamos para a Camada Dois, o Enlace. Todo computador ligado numa rede tem dois endereços diferentes: o endereço I P e o endereço MAC. Pensa assim: o I P é o seu endereço de casa — se você leva o notebook para outro lugar, ele muda. Já o endereço MAC é o R G gravado de fábrica na sua placa de rede, com quarenta e oito bits em hexadecimal. Os primeiros vinte e quatro bits identificam quem fabricou a placa, e os outros vinte e quatro são o número de série único dela.

Só que lembra da aula um? O Switch de camada dois só entende endereço MAC. Então, se o seu computador quer falar com o I P cento e noventa e dois ponto cento e sessenta e oito ponto zero ponto quinze, como ele descobre o MAC dessa máquina? Ele usa o protocolo A R P! O seu computador manda um grito de broadcast para todo mundo da rede local perguntando: "Quem tem esse I P? Me diz seu MAC!". Somente o dono daquele I P responde diretamente, em unicast, informando o próprio MAC. E o seu computador guarda essa resposta numa listinha temporária chamada cache A R P.

Próximo conceito fundamental: como os computadores combinam quem pode falar no cabo ou no Wi-Fi sem tudo virar bagunça?
Na rede cabeada Ethernet, padrão I três E oitocentos e dois ponto três, o método clássico é o C S M A barra C D — que significa Detecção de Colisão. O computador escuta o cabo; se estiver quieto, ele transmite. Se outro computador transmitiu no exato mesmo milissegundo e houve colisão, os dois percebem a batida, param, esperam um tempo sorteado aleatoriamente e tentam de novo. Detalhe: nos switches modernos full-duplex, há um fio exclusivo para enviar e outro para receber, então não existem colisões e o C S M A barra C D nem precisa atuar.

Já no Wi-Fi, padrão I três E oitocentos e dois ponto onze, NÃO dá para detectar colisão enquanto você transmite, porque a potência da sua própria antena abafa qualquer outro sinal no ar, além do chamado problema do nó oculto — quando dois notebooks não se enxergam entre si, mas ambos transmitem juntos para o mesmo roteador no meio. Por isso, o Wi-Fi usa o C S M A barra C A — Prevenção de Colisão! Em vez de bater e detectar depois, ele tenta evitar a batida antes, usando pausas aleatórias, confirmações obrigatórias e, opcionalmente, um pedido de licença chamado R T S e C T S. O Cebraspe adora trocar C D por C A no Wi-Fi para te derrubar!

Agora, o que é V L A N? Imagina que você tem um único switch físico no prédio da Polícia Civil, mas quer separar a rede dos Peritos da rede da Recepção para que os broadcasts e acessos não se misturem. Com V L A N, você cria redes locais virtuais dentro do mesmo switch físico, como se levantasse paredes invisíveis entre as portas. O padrão usado é o I três E oitocentos e dois ponto um Q, que cola uma etiqueta de quatro bytes dentro do quadro Ethernet dizendo a qual V L A N aquele quadro pertence. E lembre: cada V L A N vira um domínio de broadcast separado!

E o que é S T P, o Spanning Tree Protocol? Se você colocar dois cabos ligando switches para ter redundância caso um cabo arrebente, você cria um anel fechado. Um único grito de broadcast ficaria rodando nesse anel para sempre, travando a rede inteira — é a tempestade de broadcast. O S T P entra em ação e bloqueia logicamente um dos caminhos extras, deixando-o em espera. Se o cabo principal cair, o S T P libera o caminho reserva automaticamente.

Fechando com Wi-Fi: nos padrões mais modernos, guarde que o Wi-Fi seis é o oitocentos e dois ponto onze A X, focado em alta densidade de aparelhos, e o seis E liberou a faixa de seis gigahertz. Na segurança da senha, a escadinha de evolução é: W E P e W P A estão quebrados e obsoletos; W P A dois usa A E S e ainda é muito usado; e o mais novo é o W P A três, que troca a troca simples de senha pelo protocolo S A E, protegendo contra ataques de dicionário offline.

Dá uma olhada agora no Caderno Rápido da seção dois e vê como cada termo encaixa perfeitamente! Até a aula três.""",
    },
    "rd-sec-03": {
        "lessonMarkdown": """### 🎓 Aula 3 — Endereçamento IP, Máscara de Sub-rede, NAT e IPv6 (Sem Mistério!)

Essa costuma ser a parte mais temida de Redes na faculdade — principalmente **máscara de sub-rede e CIDR**. Vamos desmontar isso usando uma analogia tão simples que você nunca mais vai esquecer.

---

### 1. O que é um Endereço IPv4 e o que é uma Máscara de Sub-rede?
Um endereço IPv4 tem **32 bits** (32 zeros e uns). Para ficar legível para humanos, dividimos em **4 grupos de 8 bits** (4 octetos), cada um indo de `0` a `255` — por exemplo: `192.168.10.25`.

Todo endereço IP tem **duas partes** juntas no mesmo número:
1. **Identificação da Rede** (pense no **nome da rua / CEP**).
2. **Identificação do Host** (pense no **número da casa** naquela rua).

**Mas como o computador sabe onde termina a "rua" e onde começa o "número da casa"?**
É exatamente para isso que serve a **Máscara de Sub-rede**!
- Em binário, onde a máscara tem **`1`**, é **Rede**. Onde tem **`0`**, é **Host**.
- Na notação moderna **CIDR** (ex.: `192.168.10.25/24`), o `/24` significa literalmente: **"os primeiros 24 bits são a Rua (Rede) e os outros 8 bits (32 − 24) são as Casas (Hosts)"**!
  - `/24` = `255.255.255.0` → os 3 primeiros números (`192.168.10`) são a rede, e o último número (`.0` a `.255`) são os computadores daquela rede!

---

### 2. Por que tiramos 2 na conta de hosts (`2^(32 - n) - 2`)?
Em toda sub-rede IPv4, dois endereços **não podem ser dados a nenhum computador**:
1. O **primeiro endereço** da faixa = **Endereço da própria Rede** (o nome da rua).
2. O **último endereço** da faixa = **Endereço de Broadcast** (o megafone para falar com todos daquela rua).

**Exemplo prático que cai em prova de Perito (`/27`):**
- Prefixo `/27` → quantos bits sobraram para casas (hosts)? `32 - 27 = 5 bits`.
- Quantas combinações existem com 5 bits? `2⁵ = 32 endereços` no total.
- Tira 2 (rede e broadcast): `32 - 2 = 30 hosts válidos`!
- E o **macete do salto**: cada bloco `/27` anda de **32 em 32**!
  - 1ª sub-rede: `.0` até `.31` (rede `.0`, hosts `.1` a `.30`, broadcast `.31`).
  - 2ª sub-rede: `.32` até `.63`.
  - 3ª sub-rede: `.64` até `.95` (rede `.64`, hosts `.65` a `.94`, broadcast `.95`).
  Viu como o cálculo de sub-rede virou conta de padaria?!

---

### 3. IPs Privados × IPs Públicos e o que é NAT / PAT
Os endereços IPv4 (cerca de 4,3 bilhões) **acabaram**! Se cada celular, TV, geladeira e notebook do mundo precisasse de um IP público único, a Internet teria travado há anos.

A solução temporária genial foi criar **3 faixas de IPs Privados (RFC 1918)**:
- `10.0.0.0/8` · `172.16.0.0/12` (de `172.16` até `172.31`) · `192.168.0.0/16`.
Esses IPs funcionam como **ramais internos de um prédio**: sua casa pode usar `192.168.0.5`, a casa do seu vizinho também pode usar `192.168.0.5`, e não dá conflito porque **eles não saem diretamente para a Internet pública**!

**Então como seu celular (`192.168.0.5`) abre o Google?**
Entra o **NAT** (*Network Address Translation*) no seu roteador de casa! Ele funciona como a **recepção do prédio**:
- Quando o ramal `192.168.0.5` manda um pacote para fora, o roteador troca o remetente pelo **único IP público** que a operadora te deu e anota uma **porta** diferente para lembrar de qual aparelho era aquele pedido (essa versão com portas se chama **PAT** ou **NAPT**). Quando o Google responde, o roteador olha a porta e devolve pro aparelho certo!

Dois outros IPs especiais para decorar:
- **Loopback (`127.0.0.1` / faixa `127.0.0.0/8`):** é o espelho — aponta para o **próprio computador** (testar se sua placa/rede local funciona).
- **APIPA (`169.254.0.0/16`):** é o IP "de emergência" que o Windows inventa sozinho quando você liga o cabo mas o servidor DHCP está fora do ar (sinal clássico de que o PC não conseguiu pegar IP da rede!).

---

### 4. IPv6 — A Solução Definitiva (e suas diferenças secas!)
Para não depender mais de gambiarras como o NAT, criaram o **IPv6**:
- **Tamanho:** **128 bits** (4 vezes mais bits que o IPv4 — dá trilhões de trilhões de IPs para cada grão de areia da Terra! ⚠️ *Pegadinha PF 2021: nunca 256 bits!*).
- **Como escreve:** 8 bloquinhos de 4 dígitos **hexadecimais** (`0–9` e `a–f`) separados por dois-pontos (`:`). Para encurtar, podemos tirar zeros à esquerda de cada bloco e usar **`::`** para resumir uma sequência de blocos zerados — **mas só pode usar `::` UMA vez** no endereço (senão ninguém sabe quantos zeros tinha em cada lado!).
- **Sem Broadcast!** No IPv6 **não existe broadcast** (para acabar com o barulho de megafone nas redes gigantes). Tudo que era broadcast agora usa **Multicast** (falar só com o grupo interessado). Os 3 tipos no IPv6 são: **Unicast** (1 pra 1), **Multicast** (1 pra um grupo) e **Anycast** (1 pro nó mais próximo de um grupo).
- **Sem ARP!** No lugar do ARP, o IPv6 usa o **NDP** (*Neighbor Discovery Protocol*), que roda sobre ICMPv6. E o host consegue montar o próprio IP sozinho sem DHCP usando **SLAAC**.
- **Roteadores não fragmentam!** Se um pacote IPv6 for grande demais para um cabo no meio do caminho, o roteador **não corta** o pacote (como fazia no IPv4); ele avisa a origem para mandar pedaços menores. Isso deixa o roteamento muito mais rápido!
- **Convivência IPv4 + IPv6:** como o mundo não desliga o IPv4 de um dia pro outro, existem 3 técnicas de transição: **Dual-Stack** (máquina fala os dois idiomas), **Tunelamento** (embrulha pacote IPv6 dentro de um IPv4 para atravessar redes antigas) e **Tradução (NAT64)**.""",
        "audioScript": """Fala, Eric! Chegamos na Aula três: Endereçamento I P v quatro, Máscara de Sub-rede, N A T e I P v seis. Muita gente trava aqui na faculdade, então vamos desmontar isso de um jeito que vira conta simples.

O que é um endereço I P v quatro? É um número de trinta e dois bits, ou seja, trinta e dois zeros e uns, que a gente escreve dividido em quatro pedaços de zero a duzentos e cinquenta e cinco separados por ponto — tipo cento e noventa e dois ponto cento e sessenta e oito ponto dez ponto vinte e cinco.

Todo endereço I P carrega duas informações juntas: qual é a rede — pensa no nome da rua — e qual é o host — pensa no número da casa naquela rua.
Mas como o computador sabe onde termina o nome da rua e onde começa o número da casa? Para isso existe a Máscara de Sub-rede! Na notação moderna chamada C I D R, a gente coloca uma barra e um número no final, como barra vinte e quatro. Barra vinte e quatro quer dizer literalmente: os primeiros vinte e quatro bits são a rua, e os oito bits que sobram, porque trinta e dois menos vinte e quatro dá oito, são os números das casas!

E por que nas contas de prova a gente sempre subtrai dois do total de endereços de uma sub-rede? Porque o primeiro endereço da faixa é reservado para identificar a própria rua — é o endereço de rede — e o último endereço é reservado para o megafone da rua — o endereço de broadcast. Nenhum computador pode usar esses dois.

Vamos fazer um exemplo real que cai direto em prova de Perito: uma rede barra vinte e sete. Quanto é trinta e dois menos vinte e sete? Cinco bits para hosts. Dois elevado a cinco dá trinta e dois endereços nesse bloquinho. Tirando os dois reservados, sobram exatamente trinta endereços válidos para computadores! E o macete do salto é sensacional: se o bloco tem trinta e dois endereços, as sub-redes vão pulando de trinta e dois em trinta e dois! A primeira começa no zero e vai até o trinta e um. A segunda começa no trinta e dois e vai até o sessenta e três. A terceira começa no sessenta e quatro e vai até o noventa e cinco, onde sessenta e quatro é a rede, noventa e cinco é o broadcast, e de sessenta e cinco a noventa e quatro são os trinta hosts válidos. Olha como ficou fácil!

Agora: o que são I Ps privados e o que é N A T? Os endereços I P v quatro públicos acabaram porque existem muito mais aparelhos do que os quatro bilhões de combinações possíveis. A saída foi reservar três faixas de I Ps privados: dez barra oito, cento e setenta e dois ponto dezesseis barra doze — que vai até cento e setenta e dois ponto trinta e um — e cento e noventa e dois ponto cento e sessenta e oito barra dezesseis.
Pensa nos I Ps privados como ramais de telefone dentro de um prédio. Você e seu vizinho podem ter o mesmo ramal cento e noventa e dois ponto cento e sessenta e oito ponto zero ponto cinco sem dar conflito, porque esses I Ps não podem trafegar diretamente na Internet pública — inclusive, a Polícia Federal cobrou isso em dois mil e dezoito com a faixa cento e setenta e dois ponto dezesseis!
Para o seu celular com I P privado navegar na Internet, o roteador da sua casa faz o N A T, que é a tradução de endereços. Ele age como a recepção do prédio: pega o seu pedido, troca o remetente pelo único I P público que a operadora te deu, e usa números de porta diferentes para lembrar qual resposta volta para qual aparelho — essa versão compartilhada com portas se chama P A T.

Guarde também dois I Ps especiais de prova: cento e vinte e sete ponto zero ponto zero ponto um é o Loopback, que aponta para o próprio computador para testes internos. E cento e sessenta e nove ponto duzentos e cinquenta e quatro é o A P I P A, um I P de emergência que o sistema cria sozinho quando falha o servidor D H C P.

Para fechar, o I P v seis, que nasceu para resolver de vez a falta de endereços! Diferenças que o Cebraspe ama cobrar:
Primeiro: o I P v seis tem cento e vinte e oito bits, e não duzentos e cinquenta e seis! Foi escrito em oito grupos hexadecimais separados por dois-pontos. Você pode abreviar sequências de zeros com dois-pontos duplos, mas só uma única vez no endereço.
Segundo: NÃO existe broadcast no I P v seis! O I P v seis só tem Unicast, um para um; Multicast, um para um grupo; e Anycast, para o servidor mais próximo de um grupo.
Terceiro: como não há broadcast, acabou o A R P! Quem descobre o endereço MAC no I P v seis é o N D P, que roda em cima do I C M P v seis.
Quarto: roteadores não fragmentam pacotes I P v seis no meio do caminho; só a máquina de origem pode fragmentar, o que torna a rede muito mais veloz. E o cabeçalho tem tamanho fixo de quarenta bytes.
Por fim, enquanto o mundo migra devagar do quatro para o seis, usamos três pontes: Pilha Dupla, quando o aparelho fala os dois; Tunelamento, embalando I P v seis dentro de I P v quatro; e tradução, como o N A T sessenta e quatro.

Com isso na cabeça, o Caderno Rápido da seção três já ficou super claro! Bora para a aula quatro.""",
    },
    "rd-sec-04": {
        "lessonMarkdown": """### 🎓 Aula 4 — Como os Pacotes Encontram o Caminho na Internet (IP, ICMP e Roteamento)

Imagine que você está em Palmas (TO) e abre um site hospedado em São Paulo. Seu pacote vai passar por 10 ou 15 roteadores diferentes pelo Brasil até chegar lá. **Como cada roteador sabe para qual cabo jogar o pacote?** É disso que trata a **Camada 3 (Rede)**!

---

### 1. O que significa dizer que o IP é "Best-Effort" (melhor esforço)?
O protocolo **IP** funciona como um **carteiro comum sem aviso de recebimento**: ele pega o pacote, olha o endereço IP de destino, consulta o mapa dele (**tabela de roteamento**) e despacha para o próximo roteador mais próximo do destino.
- Ele **não** faz ligação antes de mandar (**não orientado à conexão**).
- Ele **não** garante que o pacote chegou inteiro ou na ordem certa (quem se preocupa com isso é o TCP lá na Camada 4). Se um roteador estiver lotado, o IP simplesmente descarta o pacote!

---

### 2. O que é TTL e o que é ICMP (`ping` e `traceroute`)?
- **TTL (*Time to Live*) no IPv4 / Hop Limit no IPv6:** imagine que dois roteadores ficaram mal configurados e ficam jogando um pacote um pro outro feito ping-pong infinito! Para o pacote não ficar rodando pra sempre entupindo a Internet, todo pacote nasce com um **contador de saltos** (ex.: `TTL = 64`). Cada roteador que o pacote atravessa diminui `1` desse contador. Quando o TTL chega a **`0`**, o roteador **joga o pacote fora** e devolve um aviso de erro para quem enviou!
- **ICMP (*Internet Control Message Protocol*):** é o **sistema de avisos e diagnóstico** da Camada 3 (ele não leva fotos nem páginas web; ele só leva recados técnicos tipo *"destino inalcançável"*, *"tempo esgotado"* ou *"você está aí?"*).
  - **`ping`:** manda um recado ICMP **Echo Request** (*"Oi, tá vivo?"*) e mede quanto tempo leva para voltar o **Echo Reply** (*"Tô vivo!"*).
  - **`traceroute` / `tracert`:** usa o truque do **TTL**! Primeiro manda um pacote com `TTL = 1` → o 1º roteador zera o TTL e devolve *"ICMP Time Exceeded"* revelando seu próprio IP! Depois manda com `TTL = 2` → descobre o 2º roteador! E assim vai mapeando toda a rota até o destino!

---

### 3. O que é um Sistema Autônomo (AS) e Roteamento Interno × Externo?
A Internet não é uma rede só — ela é uma **"rede de redes"**. Cada grande operadora (Vivo, Claro, Embratel, Google, USP, rede do Governo) controla o seu próprio conjunto gigante de roteadores sob uma única administração. Cada um desses "países" independentes da Internet se chama **Sistema Autônomo (AS)**.

Existem dois níveis de roteamento:
1. **IGP (Roteamento Interno):** decide os caminhos **dentro** do seu próprio "país" (dentro de um único AS). Exemplos: **RIP** e **OSPF**.
2. **EGP (Roteamento Externo):** decide os caminhos **entre países diferentes** (entre ASs diferentes — ex.: da Vivo para a rede do Google). O único usado na Internet hoje é o **BGP**.

---

### 4. RIP × OSPF × BGP (Explicados sem decoreba cega!)
- **RIP (o "boca a boca" simples — Vetor de Distância / Bellman-Ford):**
  - Cada roteador só conversa com os vizinhos diretos dizendo quantos **saltos (roteadores)** faltam até cada rede.
  - Ele **não sabe se o cabo é fibra de 10 Gbps ou cabo lento antigo** — só conta número de saltos! E tem um teto minúsculo: máximo **15 saltos** (`16` = inalcançável). Roda em **UDP porta 520**. É simples, mas lento para perceber mudanças.
- **OSPF (o "Waze com mapa completo" — Estado de Enlace / Dijkstra):**
  - Todos os roteadores da rede trocam informações sobre o estado e a **velocidade (largura de banda)** de cada link e montam um **mapa completo da cidade**.
  - Usando o algoritmo de **Dijkstra**, cada roteador calcula sozinho o caminho de **menor custo (mais rápido)**. Converge super rápido, divide redes grandes em **Áreas** (com a **Área 0** sendo o centro/backbone) e suporta sub-redes modernas (VLSM/CIDR). Detalhe que cai em prova: o OSPF roda **direto sobre o IP (protocolo 89)** — não usa TCP nem UDP!
- **BGP (a "diplomacia entre operadoras" — Vetor de Caminho / Path Vector):**
  - Liga Sistemas Autônomos diferentes na Internet usando **TCP porta 179**.
  - Aqui quem manda **não** é só o menor caminho técnico — quem manda são **políticas comerciais e administrativas**! Por exemplo: a Operadora A pode configurar o BGP para **recusar** transportar tráfego da concorrente B, ou preferir passar por um parceiro mais barato. Para evitar loops, cada pacote de rota carrega a lista de ASs por onde já passou (**`AS_PATH`**).""",
        "audioScript": """Fala, Eric! Vamos para a Aula quatro: Camada de Rede, I C M P e como funciona o Roteamento na Internet.

Quando você está em Palmas e abre um site em São Paulo, o seu pacote passa por uns dez ou quinze roteadores no caminho. Como cada roteador decide para onde jogar o pacote? Cada roteador tem um mapa chamado tabela de roteamento. Ele olha o endereço I P de destino e encaminha o pacote para o próximo salto na direção certa.

O protocolo I P, da camada três, é chamado de melhor esforço, ou best-effort, e não orientado à conexão. Na prática, ele é como o carteiro de carta simples: faz o melhor possível para entregar, mas não liga antes para avisar, não garante que vai chegar e nem garante a ordem. Se o roteador estiver congestionado, ele simplesmente descarta o pacote — quem cuida da confiabilidade é o T C P na camada de cima.

Agora, dois conceitos que caem muito: T T L e I C M P.
Imagina se dois roteadores ficassem mal configurados e jogassem o mesmo pacote um para o outro em círculo para sempre. Para evitar isso, todo pacote I P nasce com um prazo de vida chamado T T L no I P v quatro, ou Hop Limit no I P v seis. Cada roteador que o pacote atravessa diminui um desse número. Se chegar a zero, o roteador descarta o pacote e avisa o remetente que o tempo acabou.
Quem leva esses avisos técnicos e mensagens de diagnóstico é o protocolo I C M P, que também fica na camada três. Dois comandos famosos usam o I C M P: o primeiro é o ping, que manda um pedido I C M P Echo Request perguntando "você está aí?" e mede o tempo da resposta Echo Reply. O segundo é o traceroute, ou tracert no Windows, que usa o truque do T T L! Ele manda um pacote com T T L igual a um: o primeiro roteador zera e responde com I C M P Time Exceeded, revelando o próprio I P. Depois manda com T T L dois, descobrindo o segundo roteador, e assim vai desenhando toda a rota até o destino!

Agora vamos entender os protocolos de roteamento: R I P, O S P F e B G P.
Primeiro: o que é um Sistema Autônomo, ou A S? A Internet é uma rede de redes. Cada grande operadora ou instituição — como Vivo, Claro, Google ou a rede do governo — gerencia seu próprio conjunto gigante de roteadores sob uma única administração. Isso é um Sistema Autônomo.
Os protocolos que rodam dentro de um único Sistema Autônomo são chamados de I G P — roteamento interno. Já o protocolo que liga Sistemas Autônomos diferentes entre si é chamado de E G P — roteamento externo.

Olha como fica fácil lembrar dos três grandes protocolos:
Primeiro, o R I P, que é interno, do tipo Vetor de Distância, algoritmo Bellman-Ford. Ele funciona no boca a boca: os roteadores só contam quantos saltos faltam até o destino, sem ligar se o link é rápido ou lento. O limite máximo dele é quinze saltos — dezesseis já é considerado inalcançável — e ele usa U D P porta quinhentos e vinte.
Segundo, o O S P F, também interno, do tipo Estado de Enlace, algoritmo de Dijkstra. Pensa nele como o Waze: todos os roteadores compartilham o mapa completo e a largura de banda dos enlaces para calcular o caminho de menor custo, ou seja, o mais rápido. Ele suporta sub-redes modernas, divide redes grandes em áreas — sendo a Área Zero o backbone central — e atenção à pegadinha: o O S P F não usa T C P nem U D P, ele roda diretamente encapsulado sobre o protocolo I P, número oitenta e nove!
Terceiro, o B G P, que é o único protocolo externo que une a Internet inteira entre Sistemas Autônomos diferentes. Ele é do tipo Vetor de Caminho, usa T C P porta cento e setenta e nove, e o grande diferencial cobrado pelo Cebraspe é que o B G P é guiado por políticas administrativas e comerciais! Uma operadora pode configurar o B G P para bloquear ou redirecionar tráfego conforme contratos, e não apenas pelo menor caminho físico.

Tudo amarrado! Dá uma conferida na tabelinha do Caderno Rápido da seção quatro e vamos pra aula cinco!""",
    },
    "rd-sec-05": {
        "lessonMarkdown": """### 🎓 Aula 5 — Camada de Transporte: Portas, TCP × UDP e o 3-Way Handshake

Pense comigo: você está no mesmo computador (mesmo **IP**!), mas ao mesmo tempo está com o navegador aberto no YouTube, baixando um PDF, conectado num servidor SSH e recebendo um e-mail. Todos os pacotes chegam no **mesmo IP**. **Como o seu computador sabe qual pacote é do navegador e qual é do e-mail?**

---

### 1. A Analogia Perfeita: IP = Prédio · Porta = Apartamento
- O **endereço IP** (Camada 3) leva o pacote até o **prédio certo** (o seu computador).
- O **número da Porta** (Camada 4 — vai de `0` a `65.535`) entrega o pacote no **apartamento certo** (o programa certo dentro do computador)!
  - Ex.: porta `443` = servidor web HTTPS; porta `22` = SSH; porta `25` = servidor de e-mail SMTP.
  - Por isso a Camada 4 (Transporte) faz a comunicação **processo-a-processo** (aplicativo ↔ aplicativo).

---

### 2. TCP × UDP: Carta Registrada × Cartão Postal
Na Camada 4 existem dois "correios" principais — **TCP** e **UDP** — e o Cebraspe cobra a diferença entre eles em quase toda prova!

- **TCP (a Carta Registrada com Aviso de Recebimento):**
  - Antes de mandar qualquer dado, ele faz uma "ligação de confirmação" em 3 passos chamada **Three-Way Handshake** (aperto de mão de 3 vias):
    1. Cliente → Servidor: **`SYN`** (*"Oi, quero conversar, meu número inicial é X!"*)
    2. Servidor → Cliente: **`SYN + ACK`** (*"Beleza, te ouvi! Quero conversar também!"*)
    3. Cliente → Servidor: **`ACK`** (*"Combinado, vamos começar!"*)
  - Durante a conversa, se algum pedaço se perder no caminho, o destino não confirma (**ACK**) e o remetente **reenvia** automaticamente. Se chegarem fora de ordem (pedaço 3 antes do 2), o TCP **reorganiza** antes de entregar ao navegador.
  - Quando termina, encerram educadamente com **`FIN` / `ACK`** (ou derrubam de vez com **`RST`** = Reset).
  - **Preço disso:** cabeçalho maior (**mínimo 20 bytes**) e um pouco mais de demora (*overhead*).
  - **Quando usar:** quando **nenhum bit pode se perder** — páginas web, download de arquivos, e-mail, SSH, banco.

- **UDP (o Cartão Postal / Ligação ao Vivo):**
  - **Não** faz aperto de mão antes (**não orientado à conexão**). Simplesmente joga o datagrama na rede e pronto!
  - Se um pedaço se perder, **não reenvia**. Se chegar fora de ordem, **não ordena**.
  - **Grande vantagem:** cabeçalho minúsculo (**fixo de 8 bytes**) e **latência baixíssima**!
  - **Quando usar:** quando **velocidade importa mais que reenviar algo velho** — chamada de voz (VoIP), vídeo ao vivo, jogos online (não adianta reenviar 2 segundos depois uma sílaba que já passou!), consultas rápidas de **DNS** e **DHCP**.

---

### 3. Controle de Fluxo × Controle de Congestionamento (Pegadinha de Perito!)
Muita gente confunde os dois no TCP — mas a diferença é super intuitiva:
- **Controle de Fluxo:** protege o **DESTINATÁRIO**. Imagina um servidor gigante mandando dados super rápido para um celular fraquinho. O celular avisa no cabeçalho TCP quanto espaço ainda tem na memória dele (**Janela Deslizante / `rwnd`**): *"Ei, vai devagar que minha caixa de entrada só cabe mais 4 KB!"*.
- **Controle de Congestionamento:** protege a **ESTRADA (a rede / roteadores)**. Mesmo que o celular seja super rápido, a Internet no meio pode estar engarrafada. O TCP percebe perdas/atrasos e freia a velocidade de envio (**`cwnd`** — *Slow Start*) para não travar os roteadores do caminho.

---

### 4. Como decorar a Tabela de Portas sem sofrer?
Pense nas portas em **bloquinhos de família**:
- **Arquivos & Terminal (as 20s):** `20/21` = FTP (20 dados, 21 controle — sem criptografia!) · `22` = **SSH** (seguro/criptografado) · `23` = **Telnet** (texto claro, inseguro).
- **E-mail:** `25` (e `465/587`) = **SMTP** (envia) · `110` (`995` seguro) = **POP3** · `143` (`993` seguro) = **IMAP**.
- **Infraestrutura básica (UDP!):** `53` = **DNS** *(UDP nas consultas, TCP em transferência de zona e > 512 bytes!)* · `67/68` = **DHCP** (UDP) · `161/162` = **SNMP** (UDP, monitoramento).
- **Web & Acesso:** `80` = **HTTP** · `443` = **HTTPS** · `179` = **BGP** (TCP) · `3389` = **RDP** (Área de Trabalho Remota do Windows).""",
        "audioScript": """Fala, Eric! Vamos para a Aula cinco: Camada de Transporte, Portas, T C P versus U D P e o famoso Three-Way Handshake.

Para entender para que serve a camada quatro, pensa no seu computador agora: ele tem um único endereço I P, mas ao mesmo tempo está com o navegador aberto, baixando um arquivo e recebendo e-mail. Como o sistema sabe qual pacote vai para qual programa?
Guarda essa analogia de ouro: o endereço I P é o endereço do prédio; o número da Porta é o número do apartamento! A camada de rede leva a carta até o prédio, e a camada de transporte entrega no apartamento certo, ou seja, no aplicativo certo. As portas vão de zero a sessenta e cinco mil quinhentos e trinta e cinco, e as mais famosas ficam entre zero e mil e vinte e três, chamadas de portas bem conhecidas.

Na camada de transporte existem dois grandes protocolos: T C P e U D P.
O T C P é como uma carta registrada com aviso de recebimento. Antes de mandar qualquer arquivo, ele faz uma combinação em três passos chamada Three-Way Handshake: o cliente manda um sinal S Y N dizendo "Oi, quero conectar"; o servidor responde S Y N com A C K dizendo "Te ouvi, vamos conectar"; e o cliente fecha com um A C K dizendo "Combinado!". Só depois disso os dados começam a viajar.
Durante a transmissão, o T C P garante confiabilidade: se um pedaço sumir, ele reenvia; se chegar fora de ordem, ele coloca em ordem. Para encerrar a conversa com educação, usa a flag F I N; e para derrubar bruscamente, usa R S T, de Reset. O preço dessa segurança toda é um cabeçalho maior, de no mínimo vinte bytes, e um pouco mais de atraso. Ele é usado onde nada pode se perder: web, e-mail, S S H, F T P e B G P.

Já o U D P é como um cartão postal ou uma ligação ao vivo: ele não faz aperto de mão antes — não é orientado à conexão —, não garante entrega, não reenvia pacote perdido e não ordena nada. Mas tem um cabeçalho fixo minúsculo de apenas oito bytes e velocidade máxima! É perfeito para voz sobre I P, vídeo ao vivo, jogos, consultas rápidas de D N S, D H C P e S N M P.

Agora uma distinção que o Cebraspe adora em provas de Perito: Controle de Fluxo não é igual a Controle de Congestionamento! Ambos são feitos pelo T C P, mas protegem coisas diferentes. O Controle de Fluxo protege o receptor, usando a janela deslizante para o emissor não afogar a memória do destinatário. Já o Controle de Congestionamento protege a rede — os roteadores no meio do caminho — freando o envio quando percebe que a estrada está engarrafada.

Para fechar, vamos agrupar as portas que mais caem em prova por família para ficar fácil de fixar:
Na casa dos vinte: vinte e vinte e um são do F T P, em texto claro — vinte para dados e vinte e um para controle. Vinte e dois é o S S H, acesso remoto criptografado. Vinte e três é o Telnet, acesso remoto antigo em texto claro, inseguro.
No e-mail: vinte e cinco — além de quatrocentos e sessenta e cinco e quinhentos e oitenta e sete seguros — são do S M T P, que envia e-mails. Cento e dez, ou novecentos e noventa e cinco seguro, é o P O P três. Cento e quarenta e três, ou novecentos e noventa e três seguro, é o I M A P.
Na infraestrutura: cinquenta e três é o D N S — atenção, usa U D P nas consultas comuns e T C P na transferência de zona ou respostas maiores que quinhentos e doze bytes! Sessenta e sete e sessenta e oito em U D P são do D H C P. Cento e sessenta e um e cento e sessenta e dois em U D P são do S N M P, de monitoramento.
E para encerrar: oitenta é H T T P, quatrocentos e quarenta e três é H T T P S, cento e setenta e nove T C P é o B G P, e três mil trezentos e oitenta e nove é o R D P do Windows.

Dá uma passada no Caderno Rápido da seção cinco e nas Tabelas Flash de portas — essa tabela vale ouro na prova! Até a aula seis.""",
    },
    "rd-sec-06": {
        "lessonMarkdown": """### 🎓 Aula 6 — Camada de Aplicação: DNS, DHCP, HTTP/HTTPS, E-mail e Proxy

Aqui estão os protocolos que interagem diretamente com os aplicativos que você usa todo dia. Vamos entender o papel exato de cada um!

---

### 1. DNS — A Lista Telefônica da Internet (Porta 53 — UDP e TCP)
Humanos decoram nomes (`gov.br`, `google.com`), mas roteadores só entendem números (**IP**). O **DNS** traduz **nome → IP**.
- Ele é organizado em **árvore hierárquica**: servidores **Raiz (`.`)** → servidores **TLD** (`.br`, `.com`, `.gov`) → servidores **Autoritativos** (donos do domínio específico).
- **Consulta Recursiva × Iterativa:**
  - **Recursiva:** você pede ao servidor DNS da sua operadora (*"Me dá o IP do gov.br?"*) e **ele faz todo o corre-corre por você** até voltar com a resposta pronta.
  - **Iterativa:** o servidor DNS da operadora pergunta ao servidor Raiz, que responde: *"Não sei o IP, mas pergunta ali pro servidor do `.br`!"*. Ele pergunta pro `.br`, que aponta pro `.gov.br`, até achar o autoritativo.
- **Registros DNS (como "fichas" dentro da lista telefônica):**
  - **`A`** = devolve **IPv4** · **`AAAA`** = devolve **IPv6** *(4 As porque IPv6 é 4× maior que IPv4!)*.
  - **`CNAME`** = apelido (*ex.: `www.site.com` aponta para `site.com`*).
  - **`MX`** = diz qual servidor recebe os **e-mails** daquele domínio.
  - **`NS`** = diz qual é o servidor DNS autoritativo daquele domínio.
  - **`PTR`** = **reverso** — você dá o IP e ele devolve o nome *(muito usado por peritos para investigar um IP suspeito!)*.
  - **`TXT`** = campo de texto livre usado em segurança de e-mail (**SPF, DKIM, DMARC**).
- **Segurança no DNS (Pegadinha!):**
  - **DNSSEC** coloca **assinatura digital** nas respostas → garante **autenticidade e integridade** (ninguém falsificou o IP), mas **NÃO criptografa** a consulta!
  - **DoH** (*DNS over HTTPS*, porta 443) e **DoT** (*DNS over TLS*, porta 853) **criptografam** a consulta para ninguém bisbilhotar quais sites você está acessando.

---

### 2. DHCP — Como seu celular pega IP sozinho no Wi-Fi (UDP 67/68)
Quando você chega num lugar novo e conecta no Wi-Fi, você não digita IP, máscara, gateway nem DNS na mão. Quem entrega tudo isso automaticamente por um tempo de aluguel (*lease*) é o **DHCP**, numa conversa de 4 passos (**Mnemônico DORA**):
1. **D**iscover (cliente grita em broadcast): *"Tem algum servidor DHCP aí? Preciso de um IP!"*
2. **O**ffer (servidor oferece): *"Tenho o IP `192.168.0.50` livre, quer?"*
3. **R**equest (cliente aceita): *"Quero sim, pode separar o `.50` pra mim!"*
4. **A**ck (servidor confirma): *"Fechado! Toma aqui seu IP, máscara, gateway e DNS."*

---

### 3. HTTP, HTTPS e a evolução 1.1 → 2 → 3
- **HTTP** é o protocolo da Web (Camada 7 — **Aplicação**!). Ele é **Stateless** (sem memória): cada clique/requisição é independente; por isso os sites usam **cookies e tokens** para lembrar que você está logado.
- **Códigos de resposta que o servidor devolve:**
  - `2xx` = deu certo (`200 OK`, `201 Criado`).
  - `3xx` = mudou de endereço, vá para lá (`301/302 Redirecionamento`).
  - `4xx` = **erro do cliente** (`401` não autenticado, `403` proibido, `404` não encontrado).
  - `5xx` = **erro interno do servidor** (`500`, `502`, `503`).
- **HTTPS:** é o mesmo HTTP, só que trafegando dentro de um túnel criptografado **TLS/SSL** (porta 443).
  - ⚠️ **Duas pegadinhas famosas:** (1) HTTPS continua sendo **Camada de Aplicação** (nunca transporte!); (2) o cadeadinho HTTPS só garante que o **caminho** está cifrado e o certificado pertence àquele domínio — **não** significa que o site é de uma intranet nem que é livre de golpe!
- **HTTP/1.1 → HTTP/2 → HTTP/3:**
  - `1.1` mandava texto puro em fila no TCP (se um arquivo travava, atrasava os de trás = *Head-of-Line Blocking*).
  - `2` ficou **binário** e passou a mandar vários arquivos misturados em paralelo (**multiplexação**) numa única conexão TCP.
  - `3` trocou o TCP pelo protocolo **QUIC (sobre UDP)** com TLS 1.3 embutido — eliminando de vez o engarrafamento da fila TCP!

---

### 4. E-mail e Proxy (Direto × Reverso)
- **E-mail:** **SMTP** = carteiro que **envia** (só leva a carta embora!). Para **ler/receber** existem dois: **POP3** (baixa as cartas pro seu computador e, por padrão, apaga do servidor — ruim pra usar em vários aparelhos) e **IMAP** (deixa tudo guardado e **sincronizado no servidor**, igual espelho no PC e no celular).
- **Proxy** significa "procurador / intermediário":
  - **Proxy Direto (Forward):** fica na saída da rede dos **clientes** (ex.: empresa). Controla quais sites os funcionários podem acessar, guarda cache e esconde os IPs dos PCs internos.
  - **Proxy Reverso:** fica na porta da frente dos **servidores** (ex.: na frente do site de um banco). Recebe os pedidos da Internet, distribui o peso entre vários servidores (**balanceamento de carga**), faz a criptografia HTTPS e protege contra ataques.""",
        "audioScript": """Fala, Eric! Bem-vindo à Aula seis: Camada de Aplicação — os serviços que a gente usa todos os dias: D N S, D H C P, H T T P, E-mail e Proxy.

Começando pelo D N S, a lista telefônica da Internet, na porta cinquenta e três. A gente digita um nome fácil como gov ponto br, e o D N S traduz esse nome para o endereço I P numérico. Ele funciona numa hierarquia: no topo existem os servidores Raiz, abaixo deles os servidores de topo como ponto br e ponto com, e por fim os servidores autoritativos que mandam em cada domínio.
Na consulta recursiva, o seu computador pede para o servidor D N S local e ele faz toda a busca sozinho até te devolver o I P pronto. Já na consulta iterativa, o servidor local vai perguntando de degrau em degrau — o Raiz aponta pro ponto br, que aponta pro gov ponto br — até achar a resposta.

Os tipos de registro D N S que mais caem em prova são: registro A, que aponta para I P v quatro; registro A A A A, quatro letras A, que aponta para I P v seis; C N A M E, que cria um apelido de um nome para outro; M X, que informa qual é o servidor de e-mail do domínio; N S, que indica o servidor de nomes autoritativo; P T R, que faz o caminho reverso, descobrindo o nome a partir de um I P — muito usado em perícia; e T X T, usado para textos de validação de e-mail como S P F, D K I M e D M A R C.
E atenção à pegadinha de segurança do D N S: o D N S S E C assina os registros para garantir autenticidade e integridade, evitando falsificação, mas NÃO criptografa a consulta! Quem criptografa a consulta contra bisbilhoteiros é o D o H, D N S sobre H T T P S, e o D o T, D N S sobre T L S.

Segundo protocolo: D H C P, nas portas sessenta e sete e sessenta e oito U D P. É ele quem entrega automaticamente I P, máscara, gateway e D N S assim que você entra num Wi-Fi. Guarda o mnemônico D O R A, que são as quatro mensagens dessa conversa: Discover, quando o aparelho grita procurando um servidor; Offer, quando o servidor oferece um I P; Request, quando o aparelho aceita; e Ack, quando o servidor confirma o empréstimo daquele endereço.

Terceiro: H T T P e H T T P S, da Web. O H T T P é stateless, ou seja, sem memória — cada pedido é independente, e por isso os sites usam cookies e sessões para lembrar que você já fez login. Os códigos de status seguem famílias fáceis: família duzentos é sucesso; trezentos é redirecionamento; quatrocentos é erro do cliente, como quatrocentos e um não autenticado, quatrocentos e três proibido e quatrocentos e quatro não encontrado; e quinhentos é erro do servidor.
Lembre das duas pegadinhas clássicas sobre H T T P S: primeira, ele pertence à camada de Aplicação, nunca à camada de transporte; segunda, o cadeadinho H T T P S não garante que o site esteja numa intranet e nem garante que o site seja honesto — um site de golpe também pode ter certificado H T T P S! Ele garante apenas criptografia e integridade no trajeto até aquele domínio.
Sobre a evolução: o H T T P dois virou binário e passou a multiplexar vários pedidos dentro de uma única conexão T C P. Já o H T T P três trocou o T C P pelo protocolo Q U I C sobre U D P, com T L S um ponto três embutido, acabando com o travamento de fila do T C P.

Para fechar: no e-mail, o S M T P é quem envia; o P O P três baixa as mensagens e, por padrão, apaga do servidor; e o I M A P mantém tudo sincronizado lá no servidor, ideal para ler no PC e no celular.
Por fim, Proxy significa intermediário. O Proxy Direto fica junto dos clientes, filtrando sites, fazendo cache e escondendo a rede interna. Já o Proxy Reverso fica na frente dos servidores de um site, distribuindo a carga entre várias máquinas, cuidando do H T T P S e protegendo os servidores reais.

Confere agora a tabela da seção seis e bora para a aula sete, que é a favorita das provas de Perito: Segurança, I P Sec e Forense de Redes!""",
    },
    "rd-sec-07": {
        "lessonMarkdown": """### 🎓 Aula 7 — Segurança de Redes, IPSec, Ataques e Forense (Foco Perito Oficial!)

Essa é a aula mais importante para **Perito Criminal / Polícia Civil**. Vamos usar a analogia de um **condomínio de alta segurança** para você nunca mais confundir Firewall, IDS, IPS, SIEM, DMZ e IPSec!

---

### 1. A Equipe de Segurança do Condomínio
- **Firewall Stateless (Filtro de Pacotes):** é o porteiro com uma listinha simples na mão. Ele olha cada pacote **isoladamente** (só IP de origem, IP de destino e porta) e libera ou barra. Não lembra de quem já entrou ou saiu antes.
- **Firewall Stateful (Inspeção de Estado):** é o porteiro com **caderno de registro**. Ele lembra das conexões abertas! Se você saiu para buscar uma encomenda no Google, ele sabe que a resposta voltando do Google pertence à sua conexão e deixa passar.
- **NGFW (*Next-Gen Firewall*):** além de IP e porta, abre o pacote até a Camada 7 para saber **qual aplicativo** está passando (ex.: bloqueia torrent mesmo se tentar disfarçar na porta 443) e já traz IPS embutido.
- **WAF (*Web Application Firewall*):** é um segurança especialista **só em sites HTTP/HTTPS (Camada 7)** — ele reconhece e bloqueia ataques contra aplicações web como **SQL Injection** e **XSS**.
- **IDS (*Intrusion Detection System*):** são as **câmeras com alarme** — ficam observando uma cópia do tráfego (**passivo**) e **apenas avisam** quando detectam uma invasão. ⚠️ **IDS NÃO bloqueia o ataque!**
- **IPS (*Intrusion Prevention System*):** é o **segurança armado no corredor (*in-line*)** — o tráfego passa por ele; ao detectar um ataque, ele **age ativamente e bloqueia / derruba a conexão na hora**!
- **SIEM:** é a **sala de controle central** — recolhe e **correlaciona os logs** de todos os equipamentos (firewall, IDS, Windows/AD, antivírus, servidores) num único painel para enxergar ataques complexos e investigar incidentes!
- **DMZ (Zona Desmilitarizada):** é a **portaria / área de visitantes** — uma sub-rede separada entre a Internet e a rede interna da empresa. Ali ficam servidores que precisam falar com o público (site, e-mail). Se um hacker invadir o servidor do site na DMZ, ele continua barrado por outro firewall antes de chegar na rede interna!
- **Honeypot ("Pote de Mel"):** é uma **armadilha / computador isca** propositalmente convidativo para atrair invasores, registrar as técnicas deles e disparar alertas sem expor dados reais.

---

### 2. VPN e IPSec (O "Carro-Forte" da Camada 3)
Uma **VPN** cria um **túnel criptografado** sobre a Internet pública para ligar sua casa ou uma filial à matriz com privacidade. O padrão clássico mais cobrado em concurso é o **IPSec**, que atua na **Camada 3 (Rede)** — tão embaixo que os aplicativos nem precisam saber que existe criptografia!

O IPSec tem **2 protocolos** (pegadinha nº 1 da FGV e Cebraspe!) e **2 modos**:
- **Protocolo AH (*Authentication Header*):** coloca um **lacre de segurança** no pacote → garante **integridade e autenticação** (ninguém alterou e veio de quem diz ser), mas o envelope é **transparente: NÃO criptografa os dados (SEM confidencialidade)!**
- **Protocolo ESP (*Encapsulating Security Payload*):** coloca o conteúdo num **cofre trancado** → garante **CONFIDENCIALIDADE (criptografia)** + integridade + autenticação!
- **Modo Transporte:** protege **só o conteúdo (payload)** e deixa o cabeçalho IP original visível → usado diretamente entre dois computadores (*host-a-host*).
- **Modo Túnel:** pega o **pacote IP inteiro (cabeçalho + dados)** e embrulha dentro de um **novo pacote IP** → usado em **VPNs entre roteadores/gateways** (*gateway-a-gateway*), escondendo até os IPs internos!
- **IKE:** é o protocolo que negocia as chaves secretas em **2 fases** (Fase 1 abre um canal seguro de negociação; Fase 2 combina as chaves do túnel IPSec de dados).

---

### 3. Como cada Ataque funciona na prática (sem confundir nenhum!)
- **SYN Flood (Ataque TCP):** lembra do 3-way handshake (`SYN → SYN-ACK → ACK`)? O atacante manda milhares de **`SYN`** falsos (*"Oi, quero falar!"*), o servidor responde **`SYN-ACK`** e reserva memória esperando o `ACK` final... mas o atacante **nunca responde**! A fila de conexões semiabertas lota e o servidor trava para usuários reais (**Negação de Serviço — DoS**). ⚠️ É ataque **TCP** (nunca UDP nem ICMP!).
- **Smurf (Ataque ICMP):** o atacante manda um `ping` (**ICMP Echo Request**) para o **broadcast** de uma rede inteira, mas falsifica o remetente colocando o **IP da vítima**. Centenas de computadores respondem o `ping` ao mesmo tempo na cabeça da vítima, derrubando a conexão dela!
- **ARP Spoofing × MAC Flooding (A dupla que o Cebraspe troca!):**
  - **ARP Spoofing:** o atacante manda respostas ARP falsas dizendo pro seu PC *"Eu sou o roteador!"* e pro roteador *"Eu sou o PC da vítima!"*. Assim ele fica no meio ouvindo e alterando tudo (**Man-in-the-Middle — MitM**).
  - **MAC Flooding:** o atacante bombardeia o **switch** com milhares de endereços MAC falsos até encher a memória (**tabela CAM**) dele. Quando a tabela lota, o switch não sabe mais onde ninguém está e passa a repetir tudo para todas as portas igual a um **hub**, deixando o atacante farejar o tráfego!
- **DNS Spoofing / Cache Poisoning:** o atacante envenena o servidor DNS associando `banco.com.br` ao IP do site falso dele (**Pharming**).
- **Sniffing:** escutar passivamente o tráfego da rede capturando senhas e dados que viajam sem criptografia (HTTP, Telnet, FTP).
- **DDoS:** negação de serviço **Distribuída** — em vez de 1 computador atacando, milhares de máquinas infectadas (**botnet / zumbis**) atacam juntas para derrubar a **Disponibilidade**.

---

### 4. Forense de Redes (A Rotina do Perito Oficial!)
- **Wireshark e tcpdump:** são programas que capturam e abrem os pacotes da rede (salvos em arquivos `.pcap`).
- **O que é Modo Promíscuo?** Normalmente, sua placa de rede ignora pacotes que não têm o seu MAC como destino. No **modo promíscuo**, a placa aceita e grava **todos os pacotes que passarem por ela**, mesmo de outros computadores. ⚠️ **Por questão de segurança do sistema operacional, ativar modo promíscuo exige privilégio de Administrador / `root`** — um usuário comum não consegue!
- **Coleta volátil & Cadeia de Custódia:** dados de rede somem se o computador for desligado (conexões abertas, cache ARP, tabela de rotas, cache DNS). Por isso o perito coleta primeiro os dados voláteis e calcula o **hash (SHA-256)** de cada evidência capturada para garantir integridade jurídica (CPP, arts. 158-A e seguintes).""",
        "audioScript": """Fala, Eric! Chegamos na Aula sete: Segurança de Redes, I P Sec, Ataques e Forense — o tema queridinho das provas de Perito Oficial tanto do Cebraspe quanto da F G V.

Para nunca mais confundir os equipamentos de segurança, pensa num condomínio de alto padrão:
Primeiro, o Firewall Stateless, ou filtro de pacotes. Ele é o porteiro que olha cada pessoa de forma avulsa, conferindo só I P, porta e protocolo, sem lembrar de quem saiu antes.
O Firewall Stateful é o porteiro com caderno de controle: ele acompanha o estado das conexões ativas, sabendo se um pacote que está voltando pertence a uma conversa legítima iniciada lá dentro.
O Next-Generation Firewall vai além: abre o conteúdo até a camada sete para identificar qual aplicativo está trafegando.
E o W A F, Web Application Firewall, é um especialista focado em proteger sites H T T P e H T T P S contra ataques como S Q L Injection e X S S.

Agora, a tríade que a F G V ama cobrar: I D S, I P S e S I E M.
O I D S, Sistema de Detecção de Intrusão, é como uma câmera com alarme: ele é passivo, monitora o tráfego e gera alertas, mas NÃO bloqueia nada sozinho.
O I P S, Sistema de Prevenção de Intrusão, é o segurança posicionado no corredor: o tráfego passa por ele e, se detectar ataque, ele age ativamente e bloqueia a conexão em tempo real!
E o S I E M é a central de monitoramento que recolhe e correlaciona os logs de todos os equipamentos — firewalls, I D S, servidores e estações — para o perito e a equipe de segurança enxergarem o ataque completo.
Ainda no condomínio: a D M Z, Zona Desmilitarizada, é uma área isolada intermediária onde ficam servidores acessíveis pela Internet, como o site público, protegendo a rede interna caso sejam invadidos. E o Honeypot é um sistema isca feito de propósito para atrair invasores e estudar como eles atacam.

Agora vamos descomplicar a V P N com I P Sec, que atua na Camada três, de Rede. Guarda duas duplas que caem toda hora:
Primeira dupla — os protocolos A H e E S P: o A H, Authentication Header, garante integridade e autenticação, mas NÃO criptografa os dados! Não fornece confidencialidade. Quem fornece confidencialidade, ou seja, criptografia, além de integridade, é o E S P!
Segunda dupla — os modos de operação: no Modo Transporte, o I P Sec protege só os dados e mantém o cabeçalho I P original, usado direto entre dois hosts. Já no Modo Túnel, ele encapsula o pacote I P inteiro dentro de um novo pacote I P, sendo o padrão para V P Ns de roteador a roteador. E a negociação de chaves é feita pelo protocolo I K E em duas fases.

Vamos ver agora a mecânica real de cada ataque para você não cair nas trocas da banca:
No S Y N Flood, o atacante explora o aperto de mão do T C P: manda milhares de pedidos S Y N e nunca devolve o A C K final, lotando a memória de conexões semiabertas do servidor. Atenção: S Y N Flood é T C P — nunca U D P nem I C M P!
Quem usa I C M P é o ataque Smurf, que envia pings para broadcast fingindo ser o I P da vítima para que toda a rede bombardeie a vítima com respostas.
Outra pegadinha cirúrgica do Cebraspe é trocar A R P Spoofing por MAC Flooding. No A R P Spoofing, o invasor manda respostas A R P falsas envenenando o cache A R P das vítimas para se colocar no meio da conversa — um ataque Man-in-the-Middle. Já no MAC Flooding, o invasor bombardeia o switch com milhares de endereços MAC falsos para lotar a tabela CAM dele e fazê-lo agir como um hub!
No D N S Spoofing, ou envenenamento de cache D N S, o invasor adultera o endereço de um site para redirecionar a vítima a uma página falsa. Sniffing é farejar pacotes trafegando na rede. E D D o S é a negação de serviço distribuída usando uma rede de máquinas zumbis, chamada botnet, atacando principalmente a disponibilidade.

Por fim, o olhar de Perito Criminal: ferramentas como Wireshark e tcpdump capturam pacotes de rede. Para colocar a placa de rede em modo promíscuo — onde ela grava pacotes destinados até a outros computadores da rede — é obrigatório ter privilégio administrativo, ou seja, root no Linux ou Administrador no Windows. E lembre-se da ordem de volatilidade: conexões ativas, cache A R P e cache D N S somem ao desligar a máquina, então o perito coleta primeiro e gera o hash criptográfico para preservar a cadeia de custódia.

Falta só a Aula oito: a nossa revisão relâmpago das quatorze pegadinhas clássicas de prova! Te espero lá.""",
    },
    "rd-sec-08": {
        "lessonMarkdown": """### 🎓 Aula 8 — Revisão Falada: Como Identificar as 14 Pegadinhas Clássicas na Hora da Prova

Agora que você já entendeu **toda a lógica de Redes do zero**, esta última aula é um **treino de radar** para prova do Cebraspe e da FGV. Ao ouvir este áudio antes de resolver os blocos de questões, observe o padrão: a banca quase sempre pega uma frase **90% verdadeira** e troca **uma única palavra-chave** (um número, uma camada ou um par de siglas parecidas).

### O Radar dos 4 Tipos de Troca que a Banca Faz:
1. **Troca de Camada:** joga `HTTPS`, `DNS` ou `DHCP` para a Camada de Transporte (❌ — todos são de **Aplicação**!).
2. **Troca de Número:** muda IPv6 de **128 bits** para 256 bits (❌), ou tag 802.1Q de **4 bytes** para 16 bytes (❌).
3. **Troca de Pares Parecidos:**
   - `CSMA/CD` (cabo) × `CSMA/CA` (Wi-Fi)
   - `IDS` (alerta) × `IPS` (bloqueia)
   - `IPSec AH` (sem cifra) × `IPSec ESP` (com cifra)
   - `ARP Spoofing` (cache ARP / MitM) × `MAC Flooding` (lota tabela CAM do switch)
   - `DNSSEC` (assina/integridade) × `DoH/DoT` (criptografa/confidencialidade)
4. **Exageros Absolutos ("sempre", "exclusivamente", "garante"):**
   - *"DNS usa **exclusivamente** UDP"* → ❌ (usa TCP em transferência de zona e > 512 bytes).
   - *"HTTPS **garante** site em intranet e livre de malware"* → ❌ (só protege o canal cifrado).
   - *"Switch L2 segmenta colisão **e broadcast** nativamente"* → ❌ (broadcast só com VLAN ou Roteador).
   - *"BGP escolhe rotas **apenas** por menor número de saltos"* → ❌ (decide por políticas entre ASs).

🎧 **Dica de estudo do Eric:** ouça esta Aula 8 rapidinho (até em `1.25x` ou `1.5x`) sempre antes de partir para a aba **Memorizar** e para os blocos de **Questões**!""",
        "audioScript": """Fala, Eric! Chegamos na Aula oito — o nosso fechamento de ouro: um radar falado das quatorze pegadinhas clássicas de Redes que o Cebraspe e a F G V mais repetem em provas policiais e de Perito.

Agora que você já entendeu o porquê de cada conceito nas sete aulas anteriores, vai perceber que as bancas quase sempre usam quatro truques: trocar a camada, trocar um número, trocar um par de siglas parecidas ou enfiar um exagero como "exclusivamente" ou "garante". Vamos passar pelas quatorze armadilhas uma por uma!

Pegadinha um: "O H T T P S opera na camada de transporte". Errado! H T T P S, D N S e D H C P são todos da camada de Aplicação — mesmo usando T C P ou U D P por baixo.

Pegadinha dois: "O I P v seis tem duzentos e cinquenta e seis bits e usa broadcast". Duplamente errado! I P v seis tem cento e vinte e oito bits, NÃO tem broadcast e usa N D P sobre I C M P v seis no lugar do A R P.

Pegadinha três: "O D N S usa exclusivamente U D P na porta cinquenta e três". Errado! Cuidado com a palavra "exclusivamente": ele usa U D P nas consultas comuns, mas usa T C P na transferência de zona e em respostas maiores que quinhentos e doze bytes.

Pegadinha quatro: "Switch de camada dois segmenta domínios de colisão e de broadcast por padrão". Errado! Switch L dois segmenta só colisão. Para separar broadcast, precisa configurar V L A N ou usar um roteador.

Pegadinha cinco: "Wi-Fi usa C S M A barra C D para detectar colisões". Errado! Cabo Ethernet usa C D, detecção; Wi-Fi usa C A, prevenção!

Pegadinha seis: "A faixa cento e setenta e dois ponto dezesseis barra doze é válida diretamente na Internet pública". Errado! Essa é uma das três faixas privadas da R F C mil novecentos e dezoito, junto com dez barra oito e cento e noventa e dois ponto cento e sessenta e oito barra dezesseis — todas exigem N A T para sair pra Internet.

Pegadinha sete: "O protocolo A H do I P Sec criptografa os dados garantindo confidencialidade". Errado! A H só faz integridade e autenticação. Quem criptografa os dados no I P Sec é o E S P!

Pegadinha oito: "S Y N Flood usa pacotes U D P ou respostas I C M P Echo Reply". Errado! S Y N Flood explora o Three-Way Handshake do T C P. Quem usa I C M P em broadcast é o ataque Smurf.

Pegadinha nove: "A R P Spoofing esgota a tabela CAM do switch com milhares de endereços MAC". Errado! Lotar a tabela CAM do switch é MAC Flooding. A R P Spoofing envenena o cache A R P das vítimas para fazer Man-in-the-Middle.

Pegadinha dez: "O B G P escolhe rotas exclusivamente pela menor quantidade de saltos". Errado! Quem conta saltos até quinze é o R I P. O B G P liga Sistemas Autônomos usando políticas administrativas e comerciais.

Pegadinha onze: "O I D S bloqueia automaticamente o tráfego malicioso em tempo real". Errado! I D S é passivo, só detecta e alerta. Quem bloqueia ativamente em tempo real é o I P S!

Pegadinha doze: "O D N S S E C criptografa as consultas D N S garantindo confidencialidade". Errado! D N S S E C assina os registros, garantindo integridade e autenticidade. Para criptografar consultas, usa-se D o H ou D o T.

Pegadinha treze: "Um usuário comum pode colocar a placa em modo promíscuo no Wireshark sem privilégios". Errado! Modo promíscuo exige privilégio administrativo, root ou Administrador.

E pegadinha catorze: "O H T T P S garante que o site está numa intranet e livre de malware". Errado! O H T T P S funciona na Internet pública e só protege o canal de comunicação com criptografia e certificado do domínio.

Parabéns por completar as oito aulas do zero de Redes! Agora alterna para o Caderno Rápido para fixar visualmente, faz o Treino de Memorização do Dia um e cai pra cima das trinta questões. Rumo à aprovação como Perito Oficial da PC-TO!""",
    },
}


async def generate_audio_file(sec_id: str, text: str) -> tuple[str, int]:
    out_path = AUDIO_DIR / f"{sec_id}.mp3"
    communicate = edge_tts.Communicate(text=text, voice=VOICE)
    await communicate.save(str(out_path))
    size_kb = out_path.stat().st_size // 1024
    return sec_id, size_kb


async def generate_all_audios():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    tasks = [
        generate_audio_file(sec_id, cfg["audioScript"])
        for sec_id, cfg in LESSONS.items()
    ]
    results = await asyncio.gather(*tasks)
    for sec_id, size_kb in sorted(results):
        print(f"  MP3 gerado: public/audio/redes/{sec_id}.mp3 ({size_kb} KB)")


def update_seed():
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    subjects = data.get("subjects", [])
    redes = next((s for s in subjects if s.get("id") == "redes"), None)
    if not redes:
        raise RuntimeError("Matéria 'redes' não encontrada em seedData.json")

    for sec in redes.get("summarySections", []):
        sec_id = sec["id"]
        if sec_id in LESSONS:
            sec["lessonMarkdown"] = LESSONS[sec_id]["lessonMarkdown"]
            sec["audioPath"] = f"audio/redes/{sec_id}.mp3"

    data["generatedAt"] = datetime.now(timezone.utc).isoformat()
    SEED_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: seedData.json atualizado com {len(LESSONS)} Aulas do Zero + audioPath.")


def main():
    print(f"Gerando 8 áudio-aulas MP3 com voz neural {VOICE}...")
    asyncio.run(generate_all_audios())
    update_seed()


if __name__ == "__main__":
    main()
