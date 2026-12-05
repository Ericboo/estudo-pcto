#!/usr/bin/env python3
"""
Adiciona ou atualiza a matéria 'redes' (Redes de Computadores) em src/data/seedData.json,
no estilo caderno do professor para concursos policiais/Perito Oficial (foco Cebraspe + FGV),
com 8 seções de resumo, 7 tabelas flash, 2 treinos de memorização e 30 questões (3 dias).
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_PATH = ROOT / "src" / "data" / "seedData.json"


def build_redes_subject():
    envios = [
        "1º módulo (05/12/2026 · Estudo Autônomo PC-TO): Modelo OSI × TCP/IP, Camada Física/Enlace/VLAN/Wi-Fi, IPv4/CIDR/NAT/IPv6, Roteamento (ICMP/RIP/OSPF/BGP), Transporte (TCP/UDP/Portas), Aplicação (DNS/DHCP/HTTP/E-mail/Proxy) e Segurança/IPSec/Forense",
    ]

    topic_codes = {
        "A": "Modelo OSI × TCP/IP, Encapsulamento e Equipamentos",
        "B": "Camada Física, Enlace, Ethernet, VLAN (802.1Q) e Wi-Fi (802.11)",
        "C": "IPv4, Sub-redes (CIDR/VLSM), NAT/PAT e IPv6",
        "D": "Camada de Rede, ICMP e Roteamento (RIP, OSPF, BGP)",
        "E": "Camada de Transporte (TCP × UDP, 3-Way Handshake e Portas)",
        "F": "Camada de Aplicação (DNS, DHCP, HTTP/HTTPS, E-mail e Proxy)",
        "G": "Segurança em Redes, IPSec, Firewall/IDS/IPS, Ataques e Forense",
    }

    summary_sections = [
        {
            "id": "rd-sec-01",
            "order": 1,
            "title": "1. Modelo OSI × TCP/IP, Encapsulamento e Equipamentos",
            "markdown": """### Quadro Comparativo: OSI (7 camadas) × TCP/IP (4 ou 5 camadas)

| # | Modelo OSI (7) | TCP/IP (4 — RFC 1122) | TCP/IP (5 — Kurose/Forouzan) | PDU (Unidade) | Protocolos / Padrões-chave |
| --- | --- | --- | --- | --- | --- |
| **7** | **Aplicação** | **Aplicação** | **Aplicação** | Dados / Mensagem | HTTP/S, DNS, DHCP, SMTP, IMAP, POP3, FTP, SSH, SNMP |
| **6** | **Apresentação** | *(na Aplicação)* | *(na Aplicação)* | Dados | TLS/SSL (criptografia/formatação), MIME, JPEG, ASCII |
| **5** | **Sessão** | *(na Aplicação)* | *(na Aplicação)* | Dados | NetBIOS, RPC, PPTP, controle de diálogo/sessão |
| **4** | **Transporte** | **Transporte** | **Transporte** | **Segmento** (TCP) / **Datagrama** (UDP) | TCP, UDP, SCTP, QUIC (sobre UDP) |
| **3** | **Rede** | **Internet** | **Rede** | **Pacote** (ou Datagrama IP) | IPv4, IPv6, ICMP, IPSec, OSPF, RIP, NAT |
| **2** | **Enlace** | **Acesso à Rede** | **Enlace** | **Quadro (Frame)** | Ethernet (802.3), Wi-Fi (802.11), ARP, PPP, VLAN (802.1Q), STP |
| **1** | **Física** | *(no Acesso à Rede)* | **Física** | **Bits** | Cabos UTP, Fibra Óptica, Wi-Fi (RF), sinais elétricos/ópticos |

> 🧠 **Mnemônico das 7 camadas do OSI (de baixo pra cima — 1→7):** **"F**aça **E**studo **R**ápido **T**odo **S**ábado **A**ntes da **A**ula" → **F**ísica · **E**nlace · **R**ede · **T**ransporte · **S**essão · **A**presentação · **A**plicação.

> ⚠️ **Pegadinha Cebraspe (PF 2021):** a banca aceita **tanto** TCP/IP de **4 camadas** quanto de **5 camadas** (Kurose/Forouzan). No modelo de 5 camadas, OSI e TCP/IP têm **exatamente 5 camadas em comum**: Física, Enlace, Rede, Transporte e Aplicação (faltam Sessão e Apresentação no TCP/IP).

### Fluxo de Encapsulamento (emissor → receptor)
`Dados (L7–L5)` → **`+ Cabeçalho TCP/UDP` = Segmento (L4)** → **`+ Cabeçalho IP` = Pacote (L3)** → **`+ Cabeçalho MAC + Trailer FCS` = Quadro (L2)** → **`Bits` (L1)**

### Equipamentos × Camada × Domínios (cai MUITO!)

| Equipamento | Camada OSI | Endereço usado | Domínio de Colisão | Domínio de Broadcast |
| --- | --- | --- | --- | --- |
| **Repetidor / Hub** | L1 (Física) | Nenhum (replica bits) | **1 único** (não segmenta) | **1 único** (não segmenta) |
| **Bridge / Switch L2** | L2 (Enlace) | **MAC** (tabela CAM) | **Segmenta** (1 por porta) | **1 único** (exceto com **VLAN**) |
| **Roteador / Switch L3** | L3 (Rede) | **IP** (tabela de rotas) | **Segmenta** (1 por porta) | **Segmenta** (1 por interface) |
| **Firewall / Proxy / Gateway** | L3–L7 | IP, Porta e Aplicação | Segmenta | Segmenta |

> ⚠️ **Pegadinha clássica:** Switch L2 **separa domínios de colisão**, mas **NÃO separa domínio de broadcast** por padrão — só separa broadcast quando configurado com **VLANs** (e ainda precisa de roteador/switch L3 para comunicação *entre* VLANs).

### Abrangência e Arquitetura
- **PAN** (pessoal: Bluetooth), **LAN** (local: prédio/escritório), **MAN** (metropolitana: cidade), **WAN** (longa distância: países/Internet).
- ⚠️ **PF 2021:** LAN **não** implica conexão em tempo integral à Internet (uma LAN pode ser totalmente isolada).
- **Cliente-Servidor × P2P (Peer-to-Peer):** na arquitetura P2P pura (POLC-AL 2023), cada nó atua simultaneamente como **cliente e servidor** (*servent*), sem obrigatoriedade de servidor central.""",
        },
        {
            "id": "rd-sec-02",
            "order": 2,
            "title": "2. Camada Física, Enlace, Ethernet, VLAN (802.1Q) e Wi-Fi",
            "markdown": """### Meios de Transmissão (o que cai em prova)

| Meio | Características-chave | Pegadinha de prova |
| --- | --- | --- |
| **Par Trançado UTP** (Cat5e, Cat6, Cat6a) | Trançamento reduz interferência eletromagnética (crosstalk); conector **RJ-45**; limite padrão **100 m** | UTP = *sem* blindagem metálica; **STP** = *com* blindagem |
| **Fibra Monomodo (SMF)** | Núcleo fino (~9 µm), fonte **laser**, **longas distâncias** (dezenas de km), menor dispersão modal, mais cara | Monomodo = **M**uito longe (laser) |
| **Fibra Multimodo (MMF)** | Núcleo largo (~50/62,5 µm), fonte **LED/VCSEL**, **curtas distâncias** (campus/datacenter), mais barata | Imune a interferência eletromagnética (ambas as fibras!) |

### Controle de Acesso ao Meio: Ethernet × Wi-Fi

| Tecnologia | Padrão IEEE | Método de Acesso | Como funciona |
| --- | --- | --- | --- |
| **Ethernet (cabeada half-duplex)** | **802.3** | **CSMA/CD** (*Collision Detection*) | Escuta o meio; se houver colisão, envia sinal de *jam* e aguarda tempo aleatório (*backoff* exponencial) |
| **Wi-Fi (sem fio)** | **802.11** | **CSMA/CA** (*Collision Avoidance*) | **Evita** colisões (ACK obrigatório + RTS/CTS opcional contra problema do **nó oculto**) |

> ⚠️ **Pegadinha Cebraspe:**
> 1. Redes **Wi-Fi (802.11)** NÃO usam CSMA/CD porque o rádio não consegue transmitir e detectar colisão simultaneamente no ar → usam **CSMA/CA**.
> 2. Em redes Ethernet modernas **Full-Duplex com Switch**, não há colisões, logo o CSMA/CD fica desativado.

### Endereço MAC, ARP, VLAN e STP
- **MAC (48 bits / 6 bytes em hex, ex.: `AA:BB:CC:11:22:33`):** 24 bits iniciais = **OUI** (fabricante) + 24 bits finais = interface. Broadcast L2 = `FF:FF:FF:FF:FF:FF`.
- **ARP (Address Resolution Protocol):** descobre o **MAC** a partir de um **IP conhecido** (envia requisição em **broadcast L2**, recebe resposta em **unicast**).
- **RARP:** inverso (MAC → IP, obsoleto, substituído pelo DHCP).
- **VLAN (IEEE 802.1Q):** cria redes locais virtuais lógicas na mesma infraestrutura física; insere uma **tag de 4 bytes** (32 bits) no quadro Ethernet (com **VID de 12 bits** → até 4.094 VLANs utilizáveis). Isola **domínios de broadcast**.
- **STP (Spanning Tree Protocol — IEEE 802.1D):** evita **loops na camada 2** (tempestades de broadcast) bloqueando caminhos redundantes em switches até que o principal falhe.

### Padrões Wi-Fi (IEEE 802.11) e Segurança Wireless

| Nome comercial | Padrão IEEE | Frequência | Destaque de prova |
| --- | --- | --- | --- |
| Wi-Fi 4 | **802.11n** | 2,4 e 5 GHz | Introduziu **MIMO** |
| Wi-Fi 5 | **802.11ac** | **5 GHz** (apenas) | MU-MIMO downlink, canais largos |
| Wi-Fi 6 / 6E 🆕 | **802.11ax** | 2,4 / 5 / **6 GHz** (6E) | **OFDMA**, alta densidade de dispositivos |
| Wi-Fi 7 🆕 | **802.11be** | 2,4 / 5 / 6 GHz | MLO (Multi-Link Operation), canais de 320 MHz |

- **Segurança Wi-Fi (do pior ao melhor):**
  - **WEP** (RC4) → quebrado, obsoleto.
  - **WPA** (TKIP) → obsoleto.
  - **WPA2** (AES-CCMP) → padrão consolidado (PSK pessoal × Enterprise 802.1X/RADIUS).
  - **WPA3** 🆕 → substitui PSK por **SAE** (*Simultaneous Authentication of Equals*), protege contra ataques de dicionário offline e oferece **Forward Secrecy**.""",
        },
        {
            "id": "rd-sec-03",
            "order": 3,
            "title": "3. IPv4, Sub-redes (CIDR/VLSM), NAT/PAT e IPv6",
            "markdown": """### IPv4: Endereços Especiais que Despencam em Prova

| Faixa IPv4 | Prefixo CIDR | Uso / Regra |
| --- | --- | --- |
| `10.0.0.0` – `10.255.255.255` | `10.0.0.0/8` | **Privado (RFC 1918)** — antiga Classe A |
| `172.16.0.0` – `172.31.255.255` | `172.16.0.0/12` | **Privado (RFC 1918)** — antiga Classe B ⚠️ *(caiu na PF 2018!)* |
| `192.168.0.0` – `192.168.255.255` | `192.168.0.0/16` | **Privado (RFC 1918)** — antiga Classe C |
| `127.0.0.0` – `127.255.255.255` | `127.0.0.0/8` | **Loopback** (`127.0.0.1` = localhost, teste local da pilha TCP/IP) |
| `169.254.0.0` – `169.254.255.255` | `169.254.0.0/16` | **APIPA / Link-Local** (atribuído quando falha o DHCP) |
| `224.0.0.0` – `239.255.255.255` | `224.0.0.0/4` | **Multicast** (antiga Classe D) |

> ⚠️ **Pegadinha PF 2018:** Endereços **privados** (`10.x`, `172.16–31.x`, `192.168.x`) **NÃO são roteáveis na Internet pública**. Para sair para a Internet, passam por **NAT**.

### Cálculo Rápido de Sub-redes (CIDR / VLSM)
- **CIDR** (*Classless Inter-Domain Routing*): substituiu classes fixas por prefixo `/n` (máscara variável = **VLSM**).
- **Fórmula de hosts válidos:** `2^(32 - n) - 2` *(tira 1º endereço = **Rede** e último = **Broadcast**)*.

| Prefixo | Máscara decimal | Total de IPs | Hosts válidos (`-2`) | Uso típico |
| --- | --- | --- | --- | --- |
| **/24** | `255.255.255.0` | 256 | **254** | LAN padrão |
| **/25** | `255.255.255.128` | 128 | **126** | 2 sub-redes de /24 |
| **/26** | `255.255.255.192` | 64 | **62** | 4 sub-redes de /24 |
| **/27** | `255.255.255.224` | 32 | **30** | Muito cobrado em Perito! |
| **/28** | `255.255.255.240` | 16 | **14** | Pequeno segmento / DMZ |
| **/29** | `255.255.255.248` | 8 | **6** | Blocos pequenos |
| **/30** | `255.255.255.252` | 4 | **2** | **Enlace ponto-a-ponto** (roteador ↔ roteador) |

> 🧠 **Macete do Salto (Block Size):** `Salto = 256 - último octeto da máscara`. Ex.: `/27` → máscara `.224` → `256 - 224 = 32`. Sub-redes começam em `.0`, `.32`, `.64`, `.96`, `.128`... O broadcast é sempre `próxima rede - 1` (ex.: `.31`, `.63`).

### NAT × PAT (NAPT)
- **NAT (Network Address Translation):** traduz IP privado ↔ IP público em roteador de borda ou firewall.
- **PAT / NAPT (NAT Overload):** mapeia **vários IPs privados para 1 único IP público** diferenciando as conexões pelo **número da porta TCP/UDP** (é o que usamos em casa e nas empresas).

### IPv6 — Tudo o que o Cebraspe Cobra

| Característica | IPv4 | IPv6 |
| --- | --- | --- |
| **Tamanho** | **32 bits** (4 bytes) | **128 bits** (16 bytes) ⚠️ *(nunca 256!)* |
| **Notação** | Decimal pontuado (`192.168.0.1`) | 8 grupos de 4 dígitos **hexadecimais** separados por `:` |
| **Abreviação** | Não possui | Zeros à esquerda omitidos; `::` substitui blocos seguidos de zeros (**só 1 vez** por endereço!) |
| **Tipos de endereço** | Unicast, Broadcast, Multicast | **Unicast, Multicast e Anycast** — ⚠️ **NÃO EXISTE BROADCAST no IPv6!** |
| **Descoberta L2** | **ARP** (broadcast) | **NDP** (*Neighbor Discovery Protocol*, sobre **ICMPv6**) |
| **Autoconfiguração** | DHCP / APIPA | **SLAAC** (sem estado) ou DHCPv6 |
| **Fragmentação** | Origem e roteadores | **Apenas no nó de origem** (roteadores NÃO fragmentam IPv6!) |
| **Cabeçalho** | Variável (20–60 bytes) + checksum | **Fixo (40 bytes)** + cabeçalhos de extensão + **sem checksum** |
| **Loopback** | `127.0.0.1` | `::1` |

- **Prefixos IPv6 importantes:** `fe80::/10` = **Link-Local** (obrigatório em toda interface IPv6); `fc00::/7` (`fd00::/8`) = **Unique Local** (equivalente ao privado); `2000::/3` = **Global Unicast**; `ff00::/8` = **Multicast**.
- **Transição IPv4 → IPv6:** **Pilha Dupla (Dual-Stack)**, **Tunelamento** (IPv6 encapsulado em IPv4) e **Tradução (NAT64)**.""",
        },
        {
            "id": "rd-sec-04",
            "order": 4,
            "title": "4. Camada de Rede, ICMP e Roteamento (RIP, OSPF, BGP)",
            "markdown": """### Protocolo IP e ICMP
- **IP (Internet Protocol):** atua na **Camada 3 (Rede/Internet)**, é **não orientado à conexão** e **melhor esforço (*best-effort*)** — não garante entrega, ordem nem integridade de dados (isso fica para o TCP na L4).
- **TTL (IPv4) / Hop Limit (IPv6):** decrementado de 1 a cada roteador atravessado; ao chegar a `0`, o pacote é descartado e o roteador devolve erro **ICMP Time Exceeded** → evita loops infinitos de pacotes e é o truque usado pelo **`traceroute` / `tracert`**.
- **ICMP (Internet Control Message Protocol):** protocolo de **controle, diagnóstico e reporte de erros** da **Camada 3** (encapsulado dentro do IP — não usa porta TCP/UDP!).
  - **`ping`:** usa mensagens **ICMP Echo Request** (tipo 8) e **ICMP Echo Reply** (tipo 0).
  - Outras mensagens: *Destination Unreachable*, *Time Exceeded*, *Redirect*.

### Roteamento: IGP × EGP e Protocolos Clássicos

| Protocolo | Escopo | Tipo / Algoritmo | Métrica | Transporte / Protocolo | Pegadinha / Destaque |
| --- | --- | --- | --- | --- | --- |
| **RIP** (v1/v2) | **IGP** (interno ao AS) | **Vetor de Distância** (*Bellman-Ford*) | **Contagem de saltos (hops)** — máx. **15** (16 = inalcançável) | **UDP porta 520** | Convergência lenta; RIPv1 não suporta VLSM/CIDR (RIPv2 suporta) |
| **OSPF** (v2/v3) | **IGP** (interno ao AS) | **Estado de Enlace** (*Link-State* — **Dijkstra**) | **Custo** (inversamente proporcional à largura de banda) | Direto sobre **IP (protocolo 89)** | Convergência rápida; suporta VLSM/CIDR e áreas hierárquicas (Área 0 = backbone); v2 = IPv4, v3 = IPv6 |
| **BGP** (v4) | **EGP** (entre ASs — backbone da Internet) | **Vetor de Caminho** (*Path Vector*) | **Políticas administrativas** e atributos (`AS_PATH`, `LOCAL_PREF`, etc.) | **TCP porta 179** | Único protocolo de roteamento externo da Internet; evita loops checando o `AS_PATH` |

> 🧠 **Mnemônico de Roteamento:**
> - **R**IP = **R**uído/curto (máx. 15 **saltos**, Vetor de Distância, **Bellman-Ford**, UDP 520).
> - **O**SPF = **O** caminho mais curto (**Dijkstra**, Estado de Enlace, custo/banda, IP 89).
> - **B**GP = **B**orda entre **Sistemas Autônomos (AS)** (**Políticas** + Path Vector, **TCP 179**).

> ⚠️ **Pegadinha Cebraspe (STJ 2018 & 2025):**
> - O **BGP** NÃO escolhe rotas apenas pelo menor custo físico/saltos — ele aplica **políticas administrativas/comerciais** (pode recusar ou filtrar tráfego entre ASs).
> - O **OSPF** NÃO usa TCP nem UDP: roda diretamente encapsulado em IP (protocolo nº 89). Já o **BGP** usa **TCP (179)** e o **RIP** usa **UDP (520)**.""",
        },
        {
            "id": "rd-sec-05",
            "order": 5,
            "title": "5. Camada de Transporte: TCP × UDP, 3-Way Handshake e Portas",
            "markdown": """### Comparativo Seco: TCP × UDP (Recordista de Provas!)

| Aspecto | TCP (*Transmission Control Protocol*) | UDP (*User Datagram Protocol*) |
| --- | --- | --- |
| **Conexão** | **Orientado à conexão** (*3-way handshake*) | **Não orientado à conexão** (sem handshake) |
| **Confiabilidade** | **Confiável** (ACK, retransmissão, ordenação) | **Não confiável** (*best-effort*, pode perder ou chegar fora de ordem) |
| **Controle de Fluxo** | **Sim** (Janela Deslizante / *Window Size* — protege receptor) | **Não** |
| **Controle de Congestionamento** | **Sim** (*Slow Start*, *Congestion Avoidance* — protege a rede) | **Não** |
| **Cabeçalho** | Mínimo **20 bytes** (maior *overhead*) | Fixo **8 bytes** (baixíssimo *overhead*) |
| **Uso típico** | HTTP/S (1.1/2), SSH, FTP, SMTP, IMAP, BGP | DNS (consultas), DHCP, VoIP, Streaming, SNMP, QUIC (HTTP/3) |

### Ciclo de Vida do TCP (Flags que Caem em Prova!)
1. **Abertura (*Three-Way Handshake*):**
   - Cliente → Servidor: **`SYN`** (sincroniza nº de sequência)
   - Servidor → Cliente: **`SYN + ACK`**
   - Cliente → Servidor: **`ACK`** → conexão estabelecida! *(Alvo do ataque **SYN Flood**!)*
2. **Encerramento gracioso (4 vias):** `FIN` → `ACK` → `FIN` → `ACK`.
3. **Encerramento abrupto:** flag **`RST`** (Reset).

> ⚠️ **Pegadinha Cebraspe:** **Controle de fluxo** ≠ **Controle de congestionamento**!
> - **Fluxo:** impede que o emissor afogue o **receptor** (buffer do destino — campo *rwnd*).
> - **Congestionamento:** impede que o emissor afogue a **rede** (roteadores intermediários — variável *cwnd*).

### Faixas de Portas (16 bits: 0 a 65.535)
- **0 – 1.023:** Portas **Bem Conhecidas** (*Well-Known Ports*).
- **1.024 – 49.151:** Portas **Registradas**.
- **49.152 – 65.535:** Portas **Dinâmicas / Efêmeras** (usadas pelo cliente).

### Tabela Mestre de Portas (Decorar!)

| Porta | Protocolo | Transporte | Função / Observação |
| --- | --- | --- | --- |
| **20 / 21** | **FTP** | TCP | **20** = Dados · **21** = Controle (em texto claro!) |
| **22** | **SSH / SFTP / SCP** | TCP | Acesso remoto e transferência **criptografados** |
| **23** | **Telnet** | TCP | Acesso remoto em **texto claro** (inseguro) |
| **25** | **SMTP** | TCP | Envio/repasse de e-mail entre servidores (MSA seguro: **587** / **465**) |
| **53** | **DNS** | **UDP e TCP** | **UDP** consultas comuns; **TCP** transferência de zona (AXFR) e respostas > 512 bytes |
| **67 / 68** | **DHCP** | **UDP** | **67** = Servidor · **68** = Cliente |
| **80** | **HTTP** | TCP | Web sem criptografia |
| **110 / 995** | **POP3 / POP3S** | TCP | Recebimento de e-mail (baixa e, por padrão, apaga do servidor) |
| **143 / 993** | **IMAP / IMAPS** | TCP | Recebimento de e-mail (mantém sincronizado no servidor) |
| **161 / 162** | **SNMP** | **UDP** | Gerenciamento de rede (**161** = consultas/agente; **162** = *Traps*/alertas) |
| **179** | **BGP** | TCP | Roteamento entre Sistemas Autônomos |
| **443** | **HTTPS** | TCP *(e UDP no HTTP/3)* | HTTP sobre **TLS/SSL** |
| **3389** | **RDP** | TCP/UDP | Área de Trabalho Remota (Windows) |""",
        },
        {
            "id": "rd-sec-06",
            "order": 6,
            "title": "6. Camada de Aplicação: DNS, DHCP, HTTP/HTTPS, E-mail e Proxy",
            "markdown": """### DNS (*Domain Name System*) — Porta 53 (UDP/TCP)
- Traduz **nomes de domínio → endereços IP** (hierarquia: Raiz `.` → TLD `.br`/`.gov` → Autoritativo).
- **Consulta Recursiva × Iterativa:**
  - **Recursiva** (cliente → resolver local): o servidor assume a tarefa e devolve a resposta final pronta.
  - **Iterativa** (resolver → raiz/TLD): cada servidor responde com a melhor referência ("pergunte ao servidor X").
- **Principais Registros DNS:**

| Registro | Função |
| --- | --- |
| **A** | Domínio → **IPv4** |
| **AAAA** | Domínio → **IPv6** |
| **CNAME** | Apelido (*alias*) de um nome para outro nome canônico |
| **MX** | Servidor de **e-mail** (*Mail Exchange*) do domínio |
| **NS** | Servidor de nomes **autoritativo** da zona |
| **PTR** | Resolução **reversa** (IP → Nome — muito usado contra spam e em perícia!) |
| **TXT** | Texto arbitrário (usado em **SPF, DKIM, DMARC** para autenticar e-mails) |

- 🆕 **Segurança no DNS:** **DNSSEC** (assina digitalmente registros garantindo **integridade/autenticidade**, NÃO criptografa a consulta!) · **DoH** (*DNS over HTTPS*, porta 443) e **DoT** (*DNS over TLS*, porta 853) **criptografam** a consulta contra interceptação/sniffing.

### DHCP (*Dynamic Host Configuration Protocol*) — UDP 67/68
- Entrega automaticamente **IP, máscara, gateway padrão e DNS** por tempo limitado (*lease*).
- 🧠 **Mnemônico DORA (4 mensagens):** **D**iscover (broadcast) → **O**ffer → **R**equest → **A**ck.

### HTTP / HTTPS e Evolução (1.1 → 2 → 3)
- **Stateless** (sem estado por natureza; estado é mantido com *cookies*/sessões/tokens).
- **Métodos principais:** `GET` (seguro e idempotente), `HEAD` (só cabeçalhos), `POST` (não seguro, não idempotente — cria), `PUT` (idempotente — substitui), `DELETE` (idempotente), `PATCH` (parcial).
- **Códigos de status:** `1xx` Informativo · `2xx` Sucesso (`200 OK`, `201 Created`) · `3xx` Redirecionamento (`301`, `302`) · `4xx` Erro do **Cliente** (`400`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`) · `5xx` Erro do **Servidor** (`500`, `502`, `503`).
- 🆕 **HTTP/1.1 × HTTP/2 × HTTP/3:**
  - **HTTP/1.1:** texto puro sobre TCP; sofre com *Head-of-Line (HoL) Blocking*.
  - **HTTP/2:** protocolo **binário**, **multiplexação** de streams em 1 única conexão **TCP**, compressão de cabeçalhos (HPACK).
  - **HTTP/3:** roda sobre **QUIC (baseado em UDP)** com TLS 1.3 embutido → elimina HoL blocking do TCP!

> ⚠️ **Pegadinha Cebraspe (PF Perito 2025 & PCDF 2021):**
> 1. **HTTPS** pertence à **Camada de Aplicação** (NÃO é camada de transporte!), usando TLS/SSL logo abaixo para cifrar o HTTP.
> 2. **HTTPS** NÃO garante que o site esteja em uma intranet nem que o site seja livre de golpe/malware — garante apenas **confidencialidade, integridade e autenticação do servidor** no canal!

### E-mail e Proxy
- **SMTP** = **envia** (cliente → servidor e servidor → servidor). **POP3** = baixa e (por padrão) apaga do servidor. **IMAP** = mantém **sincronizado no servidor** (pastas, múltiplos dispositivos).
- **Proxy Direto (Forward):** fica do lado dos **clientes** (cache, filtro de conteúdo, oculta IP interno).
- **Proxy Reverso:** fica na frente dos **servidores** (balanceamento de carga, terminação TLS, proteção/WAF, oculta servidores internos).""",
        },
        {
            "id": "rd-sec-07",
            "order": 7,
            "title": "7. Segurança em Redes, IPSec, Firewall/IDS/IPS, Ataques e Forense",
            "markdown": """### Defesas de Perímetro e Monitoramento (Cebraspe & FGV!)

| Solução | Como atua | Diferencial de prova |
| --- | --- | --- |
| **Firewall Stateless** (Filtro de pacotes) | Analisa cada pacote isoladamente (IP, porta, protocolo — L3/L4) | Rápido, mas não acompanha estado da conexão |
| **Firewall Stateful** | Mantém **tabela de estado** das conexões ativas | Sabe se o pacote pertence a uma conexão legítima já aberta |
| **NGFW** (*Next-Gen Firewall*) | Inspeção profunda (DPI — L7), identifica aplicações, integra IPS | Vai muito além de IP/porta |
| **WAF** (*Web Application Firewall*) | Protege aplicações **HTTP/HTTPS (L7)** | Bloqueia SQL Injection, XSS, CSRF |
| **IDS** (*Intrusion Detection System*) | **Passivo**: monitora cópia do tráfego e **gera alertas** | **NÃO bloqueia** diretamente o tráfego |
| **IPS** (*Intrusion Prevention System*) | **Ativo (in-line)**: detecta e **bloqueia em tempo real** | Derruba conexões / descarta pacotes maliciosos |
| **SIEM** | **Correlaciona logs/eventos** de múltiplas fontes (firewall, IDS, AD, endpoints) | Visão centralizada para SOC e **investigação forense** |
| **DMZ** (*Zona Desmilitarizada*) | Sub-rede intermediária isolada entre Internet e rede interna | Hospeda servidores públicos (Web, DNS externo, e-mail) |
| **Honeypot** | Sistema-isca que simula vulnerabilidades | Atrai invasores para estudar técnicas e detectar ataques |

### VPN e IPSec (Camada 3 — Queridinho da FGV e Cebraspe!)
- **IPSec** opera na **Camada de Rede (L3)** — transparente para as aplicações.
- **Protocolos do IPSec:**
  - **AH (*Authentication Header*):** integridade + autenticação de origem + anti-replay. ⚠️ **NÃO criptografa (SEM confidencialidade)!**
  - **ESP (*Encapsulating Security Payload*):** **confidencialidade (criptografia)** + integridade + autenticação + anti-replay.
- **Modos de Operação:**
  - **Modo Transporte:** protege apenas o **payload**; preserva o cabeçalho IP original → uso *host-a-host*.
  - **Modo Túnel:** encapsula o **pacote IP inteiro** (cabeçalho + dados) em um novo pacote IP → uso em **VPN gateway-a-gateway**.
- **IKE (*Internet Key Exchange*):** negocia chaves e *Security Associations (SAs — unidirecionais)* em **2 fases** (Fase 1 = canal seguro de gerência; Fase 2 = parâmetros IPsec dos dados).

### Ataques Clássicos de Rede

| Ataque | Camada / Protocolo | Mecanismo | Pegadinha de prova |
| --- | --- | --- | --- |
| **SYN Flood** | L4 — **TCP** | Envia enxurrada de `SYN` sem concluir o `ACK` final, esgotando a fila de conexões semiabertas | ⚠️ NÃO usa UDP nem ICMP! É ataque **TCP** |
| **Smurf** | L3 — **ICMP** | Envia *ICMP Echo Request* para endereço de **broadcast** com IP de origem falsificado (vítima) | Amplificação via ICMP (vítima recebe enxurrada de *Echo Reply*) |
| **ARP Spoofing / Poisoning** | L2 — **ARP** | Envia respostas ARP falsas associando o MAC do atacante ao IP do gateway → **Man-in-the-Middle (MitM)** | ⚠️ NÃO confundir com **MAC Flooding** (que lota a tabela CAM do switch para virar "hub") |
| **DNS Spoofing / Cache Poisoning** | L7 — **DNS** | Injeta registros falsos no cache DNS redirecionando vítima a site falso (**Pharming**) | Mitigado com **DNSSEC** (autenticidade) e boas práticas de resolver |
| **Sniffing** | L2 / Placa de rede | Captura passiva de pacotes na rede (**modo promíscuo**) | Dados em texto claro (HTTP, Telnet, FTP) ficam expostos; TLS/VPN mitiga |
| **DDoS** | Várias (L3/L4/L7) | Negação de serviço **distribuída** usando *botnet* (zumbis) | Atinge primariamente a **Disponibilidade** (CID) |

### Forense de Redes (Foco Perito Oficial PC-TO)
- **Wireshark / tcpdump:** analisadores de pacotes (arquivos `.pcap` / `.pcapng`).
- ⚠️ **Pegadinha Perito (Cebraspe):** para colocar a interface em **modo promíscuo** e capturar tráfego de terceiros na rede, ferramentas como Wireshark/tcpdump exigem **privilégios administrativos (`root` / Administrador)**.
- **Vestígios voláteis em rede (ordem de volatilidade — RFC 3227):** conexões ativas (`netstat`/`ss`), cache ARP (`arp -a`), tabela de roteamento, cache DNS e tráfego em tempo real devem ser coletados **antes** de desligar a máquina, com registro de **hash (SHA-256)** para preservar a **cadeia de custódia** (CPP, art. 158-A+).""",
        },
        {
            "id": "rd-sec-08",
            "order": 8,
            "title": "8. Mapa das Pegadinhas Clássicas (Cebraspe & FGV)",
            "markdown": """Tabela de revisão rápida antes de fazer blocos de questões — cada linha aqui já derrubou milhares de candidatos em provas policiais:

| # | Afirmação pegadinha na prova | Realidade técnica (Gabarito) |
| --- | --- | --- |
| 1 | *"HTTPS opera na camada de transporte do modelo TCP/IP."* | **ERRADO** — HTTPS é **Camada de Aplicação** (HTTP sobre TLS/SSL). |
| 2 | *"IPv6 possui endereços de 256 bits e usa broadcast para descobrir MAC."* | **ERRADO** — IPv6 tem **128 bits**, **NÃO tem broadcast** e usa **NDP (ICMPv6)** em vez de ARP. |
| 3 | *"DNS usa exclusivamente UDP na porta 53."* | **ERRADO** — usa **UDP** nas consultas comuns e **TCP** em transferência de zona (AXFR) e respostas > 512 bytes. |
| 4 | *"Switch L2 segmenta domínios de colisão e de broadcast por padrão."* | **ERRADO** — segmenta **colisão**, mas **NÃO broadcast** (só com **VLAN**). |
| 5 | *"Redes Wi-Fi (802.11) utilizam CSMA/CD para detectar colisões."* | **ERRADO** — Wi-Fi usa **CSMA/CA** (*Avoidance*). CSMA/CD é da Ethernet cabeada. |
| 6 | *"Endereços da faixa 172.16.0.0/12 são válidos diretamente na Internet pública."* | **ERRADO** — é faixa **privada (RFC 1918)**, exige **NAT**. |
| 7 | *"O protocolo AH do IPSec criptografa o conteúdo garantindo confidencialidade."* | **ERRADO** — **AH** só faz integridade/autenticação. Quem criptografa é o **ESP**. |
| 8 | *"SYN Flood é um ataque baseado em pacotes UDP / ICMP Echo Reply."* | **ERRADO** — SYN Flood explora o **3-way handshake do TCP**. |
| 9 | *"ARP Spoofing esgota a tabela CAM do switch com milhares de MACs."* | **ERRADO** — isso é **MAC Flooding**. ARP Spoofing envenena o **cache ARP** (MitM). |
| 10 | *"O BGP escolhe rotas exclusivamente pela menor quantidade de saltos."* | **ERRADO** — BGP é guiado por **políticas administrativas** entre Sistemas Autônomos (AS). |
| 11 | *"IDS bloqueia automaticamente o tráfego malicioso em tempo real."* | **ERRADO** — **IDS** só detecta/alerta (passivo). Quem bloqueia ativamente é o **IPS**. |
| 12 | *"DNSSEC criptografa as consultas DNS garantindo confidencialidade."* | **ERRADO** — DNSSEC garante **autenticidade e integridade** (assinatura). Confidencialidade é com **DoH / DoT**. |
| 13 | *"Qualquer usuário comum pode rodar o Wireshark em modo promíscuo sem privilégios."* | **ERRADO** — exige privilégio administrativo (**root / Administrador**). |
| 14 | *"HTTPS garante que o servidor está em uma intranet e é livre de malware."* | **ERRADO** — HTTPS funciona na Internet pública e só protege o **trânsito** (canal cifrado + certificação do domínio). |""",
        },
    ]

    memory_tables = [
        {
            "id": "rd-mt-osi-tcpip",
            "order": 1,
            "title": "Modelo OSI × TCP/IP, PDUs e Equipamentos",
            "description": "Esconda PDU, Protocolos ou Equipamentos e teste se sabe a camada exata de cada item.",
            "headers": ["Camada OSI", "TCP/IP (4)", "PDU", "Protocolos / Equipamentos"],
            "rows": [
                ["7. Aplicação", "Aplicação", "Dados", "HTTP/S, DNS, DHCP, SMTP, IMAP, FTP, SSH · Proxy/WAF"],
                ["6. Apresentação", "Aplicação", "Dados", "TLS/SSL (cifragem/formatação), MIME, compressão"],
                ["5. Sessão", "Aplicação", "Dados", "NetBIOS, RPC, gerenciamento de diálogo"],
                ["4. Transporte", "Transporte", "Segmento / Datagrama", "TCP, UDP, QUIC · Firewall Stateful (L4)"],
                ["3. Rede", "Internet", "Pacote", "IPv4, IPv6, ICMP, IPSec, OSPF, NAT · Roteador"],
                ["2. Enlace", "Acesso à Rede", "Quadro (Frame)", "Ethernet, Wi-Fi, ARP, VLAN 802.1Q, STP · Switch L2 / Bridge"],
                ["1. Física", "Acesso à Rede", "Bits", "UTP, Fibra Óptica, RF · Hub / Repetidor"],
            ],
        },
        {
            "id": "rd-mt-portas",
            "order": 2,
            "title": "Portas Bem Conhecidas (TCP / UDP)",
            "description": "Esconda a Porta ou o Transporte — cobrança garantida em provas de Informática e Perito.",
            "headers": ["Protocolo", "Porta(s)", "Transporte", "Função principal"],
            "rows": [
                ["FTP (Dados / Controle)", "20 / 21", "TCP", "Transferência de arquivos (texto claro)"],
                ["SSH / SFTP", "22", "TCP", "Acesso remoto / arquivos criptografados"],
                ["Telnet", "23", "TCP", "Acesso remoto sem criptografia (inseguro)"],
                ["SMTP / SMTPS", "25 / 465 / 587", "TCP", "Envio e repasse de e-mails"],
                ["DNS", "53", "UDP e TCP", "UDP consultas; TCP zona (AXFR) e > 512 bytes"],
                ["DHCP", "67 (serv) / 68 (cli)", "UDP", "Atribuição dinâmica de IP/máscara/gateway/DNS"],
                ["HTTP / HTTPS", "80 / 443", "TCP (443 UDP no H3)", "Navegação Web / Web sobre TLS"],
                ["POP3 / POP3S", "110 / 995", "TCP", "Baixa e-mails (por padrão apaga do servidor)"],
                ["IMAP / IMAPS", "143 / 993", "TCP", "Lê e sincroniza e-mails no servidor"],
                ["SNMP", "161 / 162 (Trap)", "UDP", "Gerenciamento e monitoramento de rede"],
                ["BGP", "179", "TCP", "Roteamento externo entre Sistemas Autônomos (AS)"],
                ["RDP", "3389", "TCP / UDP", "Área de Trabalho Remota Windows"],
            ],
        },
        {
            "id": "rd-mt-tcp-udp",
            "order": 3,
            "title": "TCP × UDP (Comparativo Seco)",
            "description": "Esconda as colunas TCP ou UDP para fixar todas as diferenças cobradas pelo Cebraspe.",
            "headers": ["Critério", "TCP", "UDP"],
            "rows": [
                ["Orientado à conexão?", "Sim (3-way handshake: SYN → SYN-ACK → ACK)", "Não (sem handshake)"],
                ["Confiabilidade / Ordem", "Sim (ACK, retransmissão, ordenação)", "Não (best-effort)"],
                ["Controle de Fluxo", "Sim (janela deslizante — protege receptor)", "Não"],
                ["Controle de Congestionamento", "Sim (Slow Start / cwnd — protege rede)", "Não"],
                ["Cabeçalho mínimo", "20 bytes (maior overhead)", "8 bytes (ultraleve)"],
                ["Aplicações típicas", "HTTP/1.1-2, HTTPS, SSH, FTP, SMTP, BGP", "DNS (consultas), DHCP, SNMP, VoIP, Streaming, QUIC"],
            ],
        },
        {
            "id": "rd-mt-ipv4-ipv6",
            "order": 4,
            "title": "IPv4 × IPv6 e Sub-redes CIDR",
            "description": "Esconda a coluna IPv6 ou Valores — lembre: IPv6 tem 128 bits e NÃO tem broadcast.",
            "headers": ["Aspecto / Prefixo", "IPv4 / CIDR", "IPv6 / Equivalente"],
            "rows": [
                ["Tamanho do endereço", "32 bits (decimal pontuado)", "128 bits (8 grupos hexadecimais com :)"],
                ["Broadcast", "Existe (último IP da sub-rede)", "NÃO EXISTE (substituído por Multicast)"],
                ["Descoberta de MAC", "ARP (Camada 2, broadcast)", "NDP (sobre ICMPv6, multicast)"],
                ["Loopback", "127.0.0.0/8 (127.0.0.1)", "::1"],
                ["Endereços Privados / Locais", "10/8 · 172.16/12 · 192.168/16", "fc00::/7 (Unique Local) · fe80::/10 (Link-Local)"],
                ["Fragmentação", "Origem e roteadores", "Apenas no host de origem"],
                ["Hosts /24 · /26 · /27 · /30", "254 · 62 · 30 · 2 hosts válidos", "Fórmula: 2^(32 - n) - 2"],
            ],
        },
        {
            "id": "rd-mt-roteamento",
            "order": 5,
            "title": "Protocolos de Roteamento (RIP × OSPF × BGP)",
            "description": "Esconda Algoritmo, Métrica ou Transporte para dominar roteamento na prova.",
            "headers": ["Protocolo", "Escopo / Tipo", "Algoritmo / Métrica", "Transporte / Detalhe"],
            "rows": [
                ["RIP (v1/v2)", "IGP · Vetor de Distância", "Bellman-Ford · Saltos (máx. 15)", "UDP porta 520 · 16 = inalcançável"],
                ["OSPF (v2/v3)", "IGP · Estado de Enlace", "Dijkstra · Custo (largura de banda)", "Direto sobre IP (proto 89) · Áreas (Área 0)"],
                ["BGP (v4)", "EGP · Vetor de Caminho", "Políticas administrativas (AS_PATH)", "TCP porta 179 · Interliga Sistemas Autônomos"],
            ],
        },
        {
            "id": "rd-mt-aplicacao",
            "order": 6,
            "title": "Aplicação: Registros DNS, DHCP e HTTP",
            "description": "Esconda a Função para testar registros DNS, fluxo DORA e status HTTP.",
            "headers": ["Item / Código", "Protocolo", "Função / Significado"],
            "rows": [
                ["A / AAAA", "DNS", "Nome → IPv4 (A) · Nome → IPv6 (AAAA)"],
                ["MX / CNAME / PTR", "DNS", "Servidor de e-mail (MX) · Apelido (CNAME) · IP→Nome reverso (PTR)"],
                ["DNSSEC × DoH/DoT", "DNS", "DNSSEC = integridade/assinatura · DoH/DoT = confidencialidade (cifra)"],
                ["D-O-R-A", "DHCP", "Discover (broadcast) → Offer → Request → Ack"],
                ["2xx / 3xx / 4xx / 5xx", "HTTP", "2xx Sucesso · 3xx Redirect · 4xx Erro Cliente · 5xx Erro Servidor"],
                ["HTTP/2 × HTTP/3", "HTTP", "HTTP/2 = binário/multiplex TCP · HTTP/3 = QUIC sobre UDP"],
            ],
        },
        {
            "id": "rd-mt-seguranca",
            "order": 7,
            "title": "Segurança de Redes, IPSec e Ataques",
            "description": "Esconda a Característica/Diferencial — foco total nas pegadinhas Cebraspe e FGV.",
            "headers": ["Conceito / Ataque", "Camada / Tipo", "Regra de ouro para a prova"],
            "rows": [
                ["IDS × IPS", "Detecção × Prevenção", "IDS = passivo (alerta) · IPS = ativo/in-line (bloqueia em tempo real)"],
                ["SIEM", "Correlação / Forense", "Centraliza e correlaciona logs de firewalls, IDS, AD e endpoints"],
                ["IPSec AH × ESP", "Camada 3 (Rede)", "AH = integridade/autenticação (SEM cifra) · ESP = cifra + integridade"],
                ["IPSec Transporte × Túnel", "Camada 3 (Rede)", "Transporte = payload (host-host) · Túnel = pacote IP inteiro (VPN gw-gw)"],
                ["SYN Flood", "TCP (L4)", "Envia SYN sem ACK final → esgota fila semiaberta (NÃO é UDP/ICMP)"],
                ["ARP Spoofing × MAC Flooding", "Enlace (L2)", "ARP Spoofing = envenena cache ARP (MitM) · MAC Flooding = lota CAM do switch"],
                ["Wireshark (promíscuo)", "Forense de Redes", "Captura tráfego alheio exige privilégio administrativo (root / Admin)"],
            ],
        },
    ]

    drills = [
        {
            "id": "rd-drill-dia-01",
            "day": 1,
            "date": "05/12/2026",
            "title": "Dia 1 · Camadas, Portas, TCP×UDP e IPv4/IPv6",
            "intro": "Treino base de memorização ativa de Redes para provas policiais Cebraspe: localização de protocolos nas camadas, portas obrigatórias, diferenças secas TCP×UDP e armadilhas de IPv4/IPv6.",
            "isCurrent": True,
            "focusItems": [
                {
                    "rule": "⚠️ HTTPS, DNS e DHCP são da Camada de APLICAÇÃO (mesmo usando TCP/UDP embaixo)",
                    "example": "PF Perito 2025: dizer que HTTPS opera na camada de transporte = ERRADO",
                },
                {
                    "rule": "🧠 Switch L2 separa COLISÃO, mas NÃO separa BROADCAST (só com VLAN 802.1Q — tag de 4 bytes)",
                    "example": "Quem separa colisão E broadcast por padrão é o Roteador (L3)",
                },
                {
                    "rule": "⚠️ IPv6 = 128 bits (NÃO 256), NÃO tem broadcast, usa NDP (ICMPv6) no lugar do ARP",
                    "example": "PF 2021 derrubou candidatos trocando 128 por 256 bits",
                },
                {
                    "rule": "🧠 DNS porta 53 = UDP (consultas comuns) + TCP (transferência de zona AXFR e respostas > 512 bytes)",
                    "example": "Qualquer item dizendo 'exclusivamente UDP' = ERRADO",
                },
            ],
            "tableExercises": [
                {
                    "id": "rd-d1-t1",
                    "title": "1. Diga a Porta padrão e o Transporte (TCP/UDP)",
                    "headers": ["Protocolo", "Porta e Transporte"],
                    "rows": [
                        ["SSH", "22 / TCP"],
                        ["Telnet", "23 / TCP"],
                        ["SMTP (padrão)", "25 / TCP"],
                        ["DNS", "53 / UDP e TCP"],
                        ["DHCP", "67 e 68 / UDP"],
                        ["HTTPS", "443 / TCP"],
                        ["IMAP / IMAPS", "143 / 993 / TCP"],
                        ["SNMP", "161 e 162 / UDP"],
                    ],
                },
                {
                    "id": "rd-d1-t2",
                    "title": "2. Associe à Camada OSI correta (L1 a L7)",
                    "headers": ["Protocolo / Equipamento", "Camada OSI"],
                    "rows": [
                        ["Hub / Repetidor", "L1 (Física)"],
                        ["Switch L2 / VLAN 802.1Q", "L2 (Enlace)"],
                        ["IPv4 / IPv6 / ICMP / IPSec", "L3 (Rede)"],
                        ["Roteador", "L3 (Rede)"],
                        ["TCP / UDP", "L4 (Transporte)"],
                        ["TLS / SSL (cifragem/formato)", "L6 (Apresentação)"],
                        ["HTTPS / DNS / DHCP", "L7 (Aplicação)"],
                    ],
                },
            ],
            "vfBlocks": [
                {
                    "id": "rd-d1-vf3",
                    "secNum": "3",
                    "title": "3. Verdadeiro ou Falso (Estilo Cebraspe — Camadas, Enlace e IP)",
                    "items": [
                        {
                            "key": "3.1",
                            "statement": "A pilha TCP/IP de cinco camadas e o modelo OSI possuem em comum as camadas física, de enlace, de rede, de transporte e de aplicação.",
                            "isTrue": True,
                            "explanation": "Verdadeira (PF 2021): na visão de 5 camadas (Kurose/Forouzan), faltam apenas Sessão e Apresentação no TCP/IP.",
                        },
                        {
                            "key": "3.2",
                            "statement": "O protocolo HTTPS opera na camada de transporte do modelo TCP/IP, criando um canal criptografado independente da camada de aplicação.",
                            "isTrue": False,
                            "explanation": "Falsa (PF Perito 2025): HTTPS é protocolo da camada de APLICAÇÃO (HTTP sobre TLS/SSL).",
                        },
                        {
                            "key": "3.3",
                            "statement": "O protocolo UDP realiza controle de fluxo e retransmissão automática de pacotes perdidos ponta a ponta.",
                            "isTrue": False,
                            "explanation": "Falsa: controle de fluxo, ordenação e retransmissão são características do TCP, não do UDP.",
                        },
                        {
                            "key": "3.4",
                            "statement": "Redes sem fio IEEE 802.11 (Wi-Fi) utilizam o método CSMA/CD para detectar colisões no meio físico aéreo.",
                            "isTrue": False,
                            "explanation": "Falsa: Wi-Fi utiliza CSMA/CA (Collision Avoidance). CSMA/CD é usado em Ethernet cabeada (802.3).",
                        },
                        {
                            "key": "3.5",
                            "statement": "Um switch de camada 2 segmenta domínios de colisão por porta, mas mantém todos os dispositivos no mesmo domínio de broadcast caso não haja VLAN configurada.",
                            "isTrue": True,
                            "explanation": "Verdadeira: para separar broadcast na L2, exige-se VLAN (802.1Q); quem separa broadcast nativamente é o roteador (L3).",
                        },
                        {
                            "key": "3.6",
                            "statement": "Endereços da faixa 172.16.0.0/12 são privados (RFC 1918) e não devem ser roteados diretamente na Internet pública sem tradução NAT.",
                            "isTrue": True,
                            "explanation": "Verdadeira (PF 2018): as faixas privadas RFC 1918 são 10.0.0.0/8, 172.16.0.0/12 e 192.168.0.0/16.",
                        },
                        {
                            "key": "3.7",
                            "statement": "No IPv6, cada endereço possui 256 bits e utiliza mensagens de broadcast para descobrir endereços MAC na rede local.",
                            "isTrue": False,
                            "explanation": "Falsa (duplo erro!): IPv6 tem 128 bits, NÃO possui broadcast e usa NDP (sobre ICMPv6 com multicast) para descobrir MAC.",
                        },
                        {
                            "key": "3.8",
                            "statement": "Uma sub-rede IPv4 com máscara /27 (255.255.255.224) disponibiliza exatamente 30 endereços válidos para hosts.",
                            "isTrue": True,
                            "explanation": "Verdadeira: 2^(32 - 27) - 2 = 2^5 - 2 = 32 - 2 = 30 hosts válidos (subtraindo rede e broadcast).",
                        },
                        {
                            "key": "3.9",
                            "statement": "O protocolo DNS utiliza exclusivamente o protocolo UDP na porta 53 em todas as suas operações.",
                            "isTrue": False,
                            "explanation": "Falsa (PF 2021): usa UDP na maioria das consultas, mas usa TCP na transferência de zona (AXFR) e quando a resposta excede 512 bytes.",
                        },
                        {
                            "key": "3.10",
                            "statement": "No IPv6, a fragmentação de pacotes ocorre apenas no nó de origem, não sendo realizada por roteadores intermediários.",
                            "isTrue": True,
                            "explanation": "Verdadeira: um dos grandes ganhos de desempenho do IPv6 (com Path MTU Discovery).",
                        },
                    ],
                }
            ],
            "checklist": [
                "Sei de cor as 7 camadas do OSI, suas PDUs e quais equipamentos atuam em L1, L2 e L3",
                "Sei todas as portas principais (20/21, 22, 23, 25, 53, 67/68, 80, 110, 143, 161/162, 179, 443, 3389)",
                "Diferencio TCP × UDP e sei o fluxo do 3-way handshake (SYN, SYN-ACK, ACK)",
                "Sei as 3 faixas privadas RFC 1918 + loopback 127/8 + APIPA 169.254/16 e calculo hosts /24 a /30",
                "Sei que IPv6 = 128 bits, sem broadcast, sem fragmentação em roteadores e usa NDP no lugar de ARP",
            ],
            "gabarito": {},
        },
        {
            "id": "rd-drill-dia-02",
            "day": 2,
            "date": "06/12/2026",
            "title": "Dia 2 · Roteamento, Aplicação, IPSec e Ataques/Forense",
            "intro": "Treino focado nos tópicos mais cobrados em provas de Perito Criminal (Cebraspe e FGV): RIP/OSPF/BGP, DNS/DHCP/HTTP, Firewall/IDS/IPS/SIEM, IPSec (AH×ESP) e ataques/análise forense.",
            "isCurrent": False,
            "focusItems": [
                {
                    "rule": "🧠 RIP = Vetor de Distância (máx 15 saltos, UDP 520) · OSPF = Estado de Enlace (Dijkstra, IP 89) · BGP = Políticas entre AS (TCP 179)",
                    "example": "OSPF não usa TCP nem UDP; BGP não decide só por menor número de saltos",
                },
                {
                    "rule": "⚠️ IPSec: AH = integridade/autenticação (SEM criptografia!) · ESP = confidencialidade (criptografia) + integridade",
                    "example": "Modo Túnel encapsula o pacote IP inteiro (VPN gateway-a-gateway); Modo Transporte preserva o cabeçalho IP original",
                },
                {
                    "rule": "🧠 IDS = passivo (alerta) · IPS = ativo (bloqueia em tempo real) · SIEM = correlação centralizada de logs",
                    "example": "FGV cobra exatamente essa tríade em provas de Perito",
                },
                {
                    "rule": "⚠️ SYN Flood = TCP (NÃO UDP/ICMP) · ARP Spoofing = envenena cache ARP (MitM) ≠ MAC Flooding (lota tabela CAM do switch)",
                    "example": "Wireshark em modo promíscuo exige privilégio administrativo (root / Admin)",
                },
            ],
            "tableExercises": [
                {
                    "id": "rd-d2-t1",
                    "title": "1. Classifique o Protocolo de Roteamento ou Registro DNS",
                    "headers": ["Item", "Função / Algoritmo"],
                    "rows": [
                        ["OSPF", "IGP · Estado de Enlace (Dijkstra) · IP 89"],
                        ["BGP", "EGP · Políticas entre AS · TCP 179"],
                        ["RIP", "IGP · Vetor de Distância (máx 15 saltos) · UDP 520"],
                        ["Registro AAAA", "DNS: Domínio → IPv6"],
                        ["Registro MX", "DNS: Servidor de e-mail"],
                        ["Registro PTR", "DNS: Resolução reversa (IP → Nome)"],
                        ["DHCP DORA", "Discover → Offer → Request → Ack"],
                    ],
                },
                {
                    "id": "rd-d2-t2",
                    "title": "2. Identifique a Defesa ou o Ataque de Rede",
                    "headers": ["Cenário", "Tecnologia / Ataque"],
                    "rows": [
                        ["Detecta invasão e apenas gera alerta (passivo)", "IDS"],
                        ["Detecta e bloqueia conexão maliciosa em tempo real", "IPS"],
                        ["Correlaciona logs de firewall, IDS, AD e endpoints", "SIEM"],
                        ["IPSec que fornece confidencialidade (criptografia)", "ESP"],
                        ["IPSec que faz integridade/autenticação SEM criptografar", "AH"],
                        ["Enxurrada de TCP SYN sem enviar o ACK final", "SYN Flood"],
                        ["Respostas ARP falsas para se posicionar no meio (MitM)", "ARP Spoofing"],
                        ["Inunda switch com MACs falsos para lotar tabela CAM", "MAC Flooding"],
                    ],
                },
            ],
            "vfBlocks": [
                {
                    "id": "rd-d2-vf3",
                    "secNum": "3",
                    "title": "3. Verdadeiro ou Falso (Roteamento, IPSec, Segurança e Perícia)",
                    "items": [
                        {
                            "key": "3.1",
                            "statement": "O BGP permite configurar políticas administrativas entre Sistemas Autônomos, podendo recusar ou filtrar determinado tráfego independentemente da menor distância.",
                            "isTrue": True,
                            "explanation": "Verdadeira (STJ 2018 / Cebraspe): BGP é guiado por políticas administrativas/comerciais entre ASs.",
                        },
                        {
                            "key": "3.2",
                            "statement": "O protocolo AH (Authentication Header) do IPSec garante confidencialidade dos dados por meio de criptografia simétrica.",
                            "isTrue": False,
                            "explanation": "Falsa (pegadinha clássica FGV/Cebraspe!): AH garante integridade e autenticação, mas NÃO criptografa. Quem criptografa é o ESP.",
                        },
                        {
                            "key": "3.3",
                            "statement": "No modo Túnel do IPSec, todo o pacote IP original (cabeçalho e dados) é encapsulado dentro de um novo pacote IP, sendo típico de VPNs gateway-a-gateway.",
                            "isTrue": True,
                            "explanation": "Verdadeira: já o modo Transporte protege apenas o payload e preserva o cabeçalho IP original (host-a-host).",
                        },
                        {
                            "key": "3.4",
                            "statement": "Ataques do tipo SYN Flood exploram o protocolo UDP enviando respostas ICMP Echo Reply para esgotar o servidor alvo.",
                            "isTrue": False,
                            "explanation": "Falsa: SYN Flood explora o 3-way handshake do TCP (enviando SYN sem concluir com ACK).",
                        },
                        {
                            "key": "3.5",
                            "statement": "O ARP Spoofing é uma técnica que pode ser usada para executar ataques Man-in-the-Middle (MitM) na rede local.",
                            "isTrue": True,
                            "explanation": "Verdadeira: ao envenenar o cache ARP da vítima e do gateway, o atacante intercepta o tráfego entre ambos.",
                        },
                        {
                            "key": "3.6",
                            "statement": "O DNSSEC criptografa integralmente as consultas DNS entre o cliente e o servidor, impedindo que um sniffer veja qual domínio foi consultado.",
                            "isTrue": False,
                            "explanation": "Falsa: DNSSEC assina registros (autenticidade/integridade), mas NÃO criptografa o tráfego. Confidencialidade é feita por DoH ou DoT.",
                        },
                        {
                            "key": "3.7",
                            "statement": "O HTTP/3 opera sobre o protocolo QUIC, baseado em UDP, reduzindo problemas de bloqueio Head-of-Line presentes no TCP.",
                            "isTrue": True,
                            "explanation": "Verdadeira: HTTP/3 usa QUIC (sobre UDP) com TLS 1.3 integrado.",
                        },
                        {
                            "key": "3.8",
                            "statement": "Usuários sem privilégios administrativos conseguem colocar livremente a placa de rede em modo promíscuo no Wireshark para capturar pacotes de outros hosts.",
                            "isTrue": False,
                            "explanation": "Falsa (Cebraspe Perito): capturar pacotes em modo promíscuo exige privilégios elevados (root/Administrador).",
                        },
                        {
                            "key": "3.9",
                            "statement": "O protocolo IMAP, diferentemente do padrão tradicional do POP3, mantém as mensagens sincronizadas no servidor remoto, permitindo acesso em múltiplos dispositivos.",
                            "isTrue": True,
                            "explanation": "Verdadeira: IMAP (143/993) sincroniza pastas no servidor; POP3 (110/995) baixa e, por padrão, remove do servidor.",
                        },
                        {
                            "key": "3.10",
                            "statement": "O protocolo OSPF é um protocolo de roteamento de estado de enlace (link-state) que suporta IPv4 e sub-redes com máscara de tamanho variável (VLSM).",
                            "isTrue": True,
                            "explanation": "Verdadeira (Cebraspe 2025): OSPF usa Dijkstra (link-state) e dá suporte completo a VLSM/CIDR.",
                        },
                    ],
                }
            ],
            "checklist": [
                "Diferencio RIP (distância/15 saltos), OSPF (estado de enlace/Dijkstra) e BGP (políticas/AS)",
                "Sei todos os registros DNS (A, AAAA, CNAME, MX, NS, PTR, TXT) e DNSSEC × DoH/DoT",
                "Separo IPSec AH (sem cifra) × ESP (com cifra) e Modo Transporte × Modo Túnel",
                "Diferencio Firewall (Stateless/Stateful/WAF), IDS (alerta), IPS (bloqueia) e SIEM (correlação)",
                "Diferencio SYN Flood (TCP), Smurf (ICMP), ARP Spoofing (MitM) × MAC Flooding (tabela CAM)",
            ],
            "gabarito": {},
        },
    ]

    # 30 Questões organizadas em 3 Dias (10 por dia, Shuffle de temas A–G)
    # Mix de questões reais Cebraspe/FGV pesquisadas + autorais nível Perito Oficial
    questions = [
        # ================= DIA 1 (10 questões — temas A–G) =================
        {
            "id": "rd-q-d01-01",
            "code": "A1",
            "day": 1,
            "topicCode": "A",
            "type": "ce",
            "prompt": "A pilha de protocolos TCP/IP de cinco camadas e a pilha do modelo de referência OSI têm, em comum, as camadas física, de enlace, de rede, de transporte e de aplicação.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Na abordagem de 5 camadas do TCP/IP (Kurose/Forouzan), muito adotada pelo Cebraspe, as cinco camadas coincidem com as do modelo OSI (Física, Enlace, Rede, Transporte e Aplicação), ficando de fora apenas Sessão e Apresentação.",
            "board": "CEBRASPE",
            "organ": "Polícia Federal (PF)",
            "role": "Agente / Escrivão / Papiloscopista",
            "year": 2021,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-02",
            "code": "F1",
            "day": 1,
            "topicCode": "F",
            "type": "ce",
            "prompt": "Acerca dos protocolos SSH e HTTPS, julgue o item a seguir: De acordo com o modelo TCP/IP, o protocolo HTTPS opera na camada de transporte.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Pegadinha clássica de camada! O HTTPS (HTTP sobre TLS/SSL) opera na CAMADA DE APLICAÇÃO do modelo TCP/IP (usando o TCP na camada de transporte, porta 443).",
            "board": "CEBRASPE",
            "organ": "Polícia Federal (PF)",
            "role": "Perito Criminal Federal (Informática Forense)",
            "year": 2025,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-03",
            "code": "C1",
            "day": 1,
            "topicCode": "C",
            "type": "ce",
            "prompt": "No protocolo IPv6, cada endereço tem 256 bits, que são divididos em duas partes (a primeira define a rede e a segunda identifica o host); esse protocolo elimina o uso de máscaras de sub-rede, substituindo-as por prefixos de rede fixos; por sua vez, o IPv4 utiliza endereços de 32 bits e máscaras de sub-rede variáveis para definir a separação entre rede e host.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. O IPv6 utiliza endereços de 128 bits (4 vezes o tamanho do IPv4 de 32 bits), e NÃO 256 bits! A banca inseriu um erro numérico logo na primeira frase para invalidar todo o item.",
            "board": "CEBRASPE",
            "organ": "Polícia Federal (PF)",
            "role": "Agente / Escrivão",
            "year": 2021,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-04",
            "code": "F2",
            "day": 1,
            "topicCode": "F",
            "type": "ce",
            "prompt": "O DNS utiliza o protocolo UDP para a maioria das consultas, mas pode usar o TCP para transferência de zonas e consultas cujas respostas excedam 512 bytes.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O DNS (porta 53) usa UDP por padrão por ser rápido e leve em consultas simples, mas recorre ao TCP na transferência de zona (AXFR) entre servidores primário e secundário e em respostas maiores que 512 bytes (ou quando há truncamento TC).",
            "board": "CEBRASPE",
            "organ": "Polícia Federal (PF)",
            "role": "Agente / Escrivão",
            "year": 2021,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-05",
            "code": "D1",
            "day": 1,
            "topicCode": "D",
            "type": "ce",
            "prompt": "Na comunicação entre dois dispositivos na Internet, o protocolo IP especifica o formato dos pacotes que trafegam entre roteadores e sistemas finais.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Literalidade do Kurose & Ross cobrada na PF 2021: o protocolo IP (Camada 3) especifica o formato dos pacotes (datagramas) enviados e recebidos entre roteadores e sistemas finais.",
            "board": "CEBRASPE",
            "organ": "Polícia Federal (PF)",
            "role": "Agente / Escrivão",
            "year": 2021,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-06",
            "code": "B1",
            "day": 1,
            "topicCode": "B",
            "type": "ce",
            "prompt": "No padrão IEEE 802.1Q, amplamente utilizado para tagueamento de VLANs em redes Ethernet, insere-se um identificador de 4 bytes no quadro original da rede, modificando o cabeçalho para permitir a coexistência de múltiplas redes virtuais em uma mesma infraestrutura física.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O IEEE 802.1Q insere uma tag de 4 bytes (32 bits, contendo o VLAN ID de 12 bits) no quadro Ethernet, permitindo segmentar domínios de broadcast logicamente sobre o mesmo switch físico.",
            "board": "CEBRASPE",
            "organ": "Concurso Público (TI)",
            "role": "Analista / Perito",
            "year": 2025,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-07",
            "code": "E1",
            "day": 1,
            "topicCode": "E",
            "type": "ce",
            "prompt": "O protocolo UDP (User Datagram Protocol) é orientado à conexão e implementa controle de fluxo por janela deslizante para garantir a entrega ordenada dos datagramas em aplicações de streaming.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. A banca inverteu TCP com UDP! O UDP NÃO é orientado à conexão, não garante entrega nem ordem e não implementa controle de fluxo/congestionamento. Todas essas garantias pertencem ao TCP.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-08",
            "code": "G1",
            "day": 1,
            "topicCode": "G",
            "type": "mc",
            "prompt": "A equipe de segurança de uma Polícia Civil busca um dispositivo capaz de monitorar o tráfego de rede em tempo real, identificar padrões de ataques conhecidos ou anomalias comportamentais e tomar uma ação imediata e ativa, derrubando a conexão ou bloqueando o endereço IP de origem do tráfego malicioso detectado. Esse dispositivo é denominado:",
            "baseText": "",
            "options": [
                {"key": "A", "text": "Firewall tradicional de filtragem estática de pacotes (Stateless)."},
                {"key": "B", "text": "Sistema de Detecção de Intrusão (IDS)."},
                {"key": "C", "text": "Sistema de Prevenção de Intrusão (IPS)."},
                {"key": "D", "text": "SIEM (Security Information and Event Management)."},
                {"key": "E", "text": "Servidor Proxy Reverso."},
            ],
            "answer": "C",
            "explanation": "GABARITO C. O ponto-chave é a ação ATIVA de bloqueio em tempo real (in-line) diante de assinaturas/anomalias → IPS (Intrusion Prevention System). O IDS (B) é passivo (apenas gera alertas); o SIEM (D) correlaciona logs de múltiplas fontes.",
            "board": "FGV (adaptada)",
            "organ": "Polícia Civil / TI",
            "role": "Perito Criminal",
            "year": 2024,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-09",
            "code": "C2",
            "day": 1,
            "topicCode": "C",
            "type": "ce",
            "prompt": "Endereços IP pertencentes à faixa 172.16.0.0/12 podem ser atribuídos diretamente como endereços públicos roteáveis a servidores web expostos na Internet, dispensando mecanismos de tradução de endereços.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Cobrança clássica da PF 2018! A faixa 172.16.0.0/12 (172.16.0.0 a 172.31.255.255) é reservada pela RFC 1918 para redes PRIVADAS, não sendo roteada na Internet pública e exigindo NAT para acesso externo.",
            "board": "CEBRASPE (adaptada)",
            "organ": "Polícia Federal (PF)",
            "role": "Agente / Perito",
            "year": 2018,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d01-10",
            "code": "D2",
            "day": 1,
            "topicCode": "D",
            "type": "ce",
            "prompt": "O protocolo BGP (Border Gateway Protocol) tem a capacidade de estabelecer políticas complexas para o roteamento entre sistemas autônomos (AS), podendo ser configurado para não aceitar ou não transportar determinado tipo de tráfego com base em regras administrativas.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O BGP (TCP porta 179) é o protocolo EGP (Path Vector) que interliga Sistemas Autônomos na Internet e decide rotas com base em políticas administrativas/comerciais e atributos como AS_PATH, e não apenas menor distância.",
            "board": "CEBRASPE",
            "organ": "STJ",
            "role": "Analista Judiciário — TI",
            "year": 2018,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        # ================= DIA 2 (10 questões — temas A–G) =================
        {
            "id": "rd-q-d02-01",
            "code": "A2",
            "day": 2,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Em uma arquitetura de rede peer-to-peer (P2P) pura, cada nó da rede (peer) atua simultaneamente como cliente e como servidor, consumindo e disponibilizando recursos diretamente para os demais nós sem a obrigatoriedade de um servidor central coordenador.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Na arquitetura P2P pura (descentralizada), os pares possuem funções equivalentes (serventes: cliente + servidor), dispensando servidor central obrigatório.",
            "board": "CEBRASPE",
            "organ": "POLC-AL",
            "role": "Perito Criminal (Computação)",
            "year": 2023,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-02",
            "code": "D3",
            "day": 2,
            "topicCode": "D",
            "type": "ce",
            "prompt": "O protocolo OSPF (Open Shortest Path First) foi projetado para redes IP, operando com base no algoritmo de estado de enlace (link-state), e oferece suporte ao protocolo IPv4 e ao uso de sub-redes com máscaras de comprimento variável.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O OSPF é um IGP de estado de enlace baseado no algoritmo de Dijkstra, roda diretamente sobre IP (protocolo 89) e suporta plenamente VLSM/CIDR (OSPFv2 para IPv4 e OSPFv3 para IPv6).",
            "board": "CEBRASPE",
            "organ": "Concurso Público (TI)",
            "role": "Analista / Perito",
            "year": 2025,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-03",
            "code": "G2",
            "day": 2,
            "topicCode": "G",
            "type": "ce",
            "prompt": "O protocolo AH (Authentication Header), integrante da suíte IPSec, atua na camada de rede e fornece confidencialidade aos pacotes por meio de criptografia simétrica, além de integridade e autenticação de origem.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Pegadinha clássica de Perito (Cebraspe e FGV)! O AH (Authentication Header) garante integridade, autenticação e anti-replay, mas NÃO fornece confidencialidade (não criptografa). Quem criptografa os dados no IPSec é o ESP.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-04",
            "code": "B2",
            "day": 2,
            "topicCode": "B",
            "type": "mc",
            "prompt": "No modelo de referência OSI, a camada responsável por transformar um canal de transmissão bruto em uma linha que pareça livre de erros de transmissão não detectados para a camada superior, organizando bits em quadros (frames) e realizando controle de acesso ao meio, é a camada:",
            "baseText": "",
            "options": [
                {"key": "A", "text": "Física."},
                {"key": "B", "text": "De Enlace de Dados."},
                {"key": "C", "text": "De Rede."},
                {"key": "D", "text": "De Transporte."},
                {"key": "E", "text": "De Sessão."},
            ],
            "answer": "B",
            "explanation": "GABARITO B. Definição literal do Tanenbaum cobrada na PC-PB 2022: a Camada de Enlace (L2) enquadra os bits em quadros (frames), controla acesso ao meio (MAC) e faz detecção/correção de erros enlace-a-enlace.",
            "board": "CEBRASPE (adaptada)",
            "organ": "PC-PB",
            "role": "Agente / Perito",
            "year": 2022,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-05",
            "code": "C3",
            "day": 2,
            "topicCode": "C",
            "type": "mc",
            "prompt": "Durante a segmentação da rede interna de um instituto de criminalística, um perito atribuiu o bloco CIDR 192.168.10.64/27 a um laboratório isolado. Qual é o endereço de broadcast dessa sub-rede e quantos endereços IP válidos podem ser atribuídos a hosts?",
            "baseText": "",
            "options": [
                {"key": "A", "text": "Broadcast 192.168.10.95 e 30 hosts válidos."},
                {"key": "B", "text": "Broadcast 192.168.10.95 e 32 hosts válidos."},
                {"key": "C", "text": "Broadcast 192.168.10.127 e 62 hosts válidos."},
                {"key": "D", "text": "Broadcast 192.168.10.79 e 14 hosts válidos."},
                {"key": "E", "text": "Broadcast 192.168.10.96 e 30 hosts válidos."},
            ],
            "answer": "A",
            "explanation": "GABARITO A. Para /27, sobram 32 - 27 = 5 bits para host → 2^5 = 32 endereços no bloco (salto 32). Começando em .64, a próxima sub-rede começa em .96; logo o broadcast desta é .95. Hosts válidos = 32 - 2 = 30 (.65 a .94).",
            "board": "Autoral (estilo Cebraspe/FGV)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-06",
            "code": "F3",
            "day": 2,
            "topicCode": "F",
            "type": "ce",
            "prompt": "Por questões de segurança, os servidores DNS mais modernos podem ser configurados para aceitar somente atualizações dinâmicas autorizadas e assinadas digitalmente, e os servidores DNS de mais alto nível (raiz) não aceitam atualizações dinâmicas de clientes comuns.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO (TCDF 2024). Atualizações dinâmicas seguras exigem autenticação/assinatura, e os root servers não aceitam atualizações dinâmicas arbitrárias para preservar a integridade da hierarquia global do DNS.",
            "board": "CEBRASPE",
            "organ": "TC-DF",
            "role": "Auditor / TI",
            "year": 2024,
            "confidence": "Oficial",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-07",
            "code": "G3",
            "day": 2,
            "topicCode": "G",
            "type": "ce",
            "prompt": "Ataques do tipo SYN Flood são executados em serviços baseados no protocolo UDP, nos quais o atacante envia grandes volumes de mensagens ICMP Echo Reply para esgotar os recursos de processamento do servidor alvo.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Dupla pegadinha do Cebraspe! O SYN Flood explora o 3-way handshake do protocolo TCP (enviando pacotes SYN sem concluir o ACK final). Quem usa ICMP Echo Request/Reply em broadcast é o ataque Smurf.",
            "board": "CEBRASPE (adaptada)",
            "organ": "Polícia Federal (PF)",
            "role": "Perito / Agente",
            "year": 2021,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-08",
            "code": "E2",
            "day": 2,
            "topicCode": "E",
            "type": "ce",
            "prompt": "No protocolo TCP, o mecanismo de controle de fluxo impede que um emissor rápido sobrecarregue o buffer do host receptor, enquanto o controle de congestionamento busca evitar a sobrecarga nos roteadores intermediários da rede.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Distinção técnica cobrada em provas difíceis de Redes: Controle de Fluxo protege o RECEPTOR (janela rwnd informada no cabeçalho TCP); Controle de Congestionamento protege a REDE (janela cwnd com Slow Start / Congestion Avoidance).",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-09",
            "code": "G4",
            "day": 2,
            "topicCode": "G",
            "type": "mc",
            "prompt": "Em uma investigação de acesso não autorizado a uma rede corporativa, o perito criminal precisa identificar qual componente da arquitetura de segurança realiza a correlação centralizada de eventos e logs provenientes de múltiplas fontes heterogêneas (como firewalls, servidores de diretório, IDS, endpoints e aplicações). Essa solução é denominada:",
            "baseText": "",
            "options": [
                {"key": "A", "text": "IPS."},
                {"key": "B", "text": "NGFW."},
                {"key": "C", "text": "SIEM."},
                {"key": "D", "text": "DMZ."},
                {"key": "E", "text": "Honeypot."},
            ],
            "answer": "C",
            "explanation": "GABARITO C. O SIEM (Security Information and Event Management) agrega, normaliza e correlaciona eventos de múltiplas fontes da infraestrutura, sendo essencial em SOCs e investigações forenses.",
            "board": "FGV (adaptada)",
            "organ": "Polícia Civil / Perícia",
            "role": "Perito Criminal",
            "year": 2024,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d02-10",
            "code": "F4",
            "day": 2,
            "topicCode": "F",
            "type": "ce",
            "prompt": "A presença do protocolo HTTPS na barra de endereços do navegador garante que o sítio acessado pertence a uma intranet institucional isolada e está livre de conteúdos maliciosos.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO (PCDF 2021). O HTTPS indica apenas que a comunicação entre navegador e servidor está cifrada via TLS/SSL (confidencialidade, integridade e autenticação do certificado do domínio). Ele é usado amplamente na Internet pública e sites de phishing também podem ter certificado HTTPS!",
            "board": "CEBRASPE (adaptada)",
            "organ": "PCDF",
            "role": "Agente / Escrivão",
            "year": 2021,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        # ================= DIA 3 (10 questões — temas A–G) =================
        {
            "id": "rd-q-d03-01",
            "code": "A3",
            "day": 3,
            "topicCode": "A",
            "type": "ce",
            "prompt": "Um switch tradicional de camada 2 segmenta tanto os domínios de colisão quanto os domínios de broadcast de forma nativa em cada uma de suas portas físicas, dispensando o uso de VLANs ou roteadores para isolar tráfego de broadcast.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Switch L2 segmenta apenas DOMÍNIOS DE COLISÃO (1 por porta), mantendo todas as portas no mesmo domínio de broadcast por padrão. Para segmentar broadcast exige-se VLAN (802.1Q) ou um equipamento de Camada 3 (roteador).",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-02",
            "code": "B3",
            "day": 3,
            "topicCode": "B",
            "type": "ce",
            "prompt": "Em redes locais sem fio do padrão IEEE 802.11 (Wi-Fi), adota-se o mecanismo CSMA/CA (Collision Avoidance), e não o CSMA/CD, devido à inviabilidade prática de detectar colisões simultaneamente à transmissão no meio sem fio e a fenômenos como o problema do nó oculto.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O rádio Wi-Fi não consegue ouvir colisões enquanto transmite no mesmo canal, além de sofrer com o problema do nó oculto (mitigado por RTS/CTS). Por isso 802.11 usa CSMA/CA (evitar colisões), enquanto Ethernet 802.3 usa CSMA/CD.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-03",
            "code": "C4",
            "day": 3,
            "topicCode": "C",
            "type": "ce",
            "prompt": "O NAT (Network Address Translation) é um mecanismo que pode ser executado em um roteador de borda ou em um firewall, consistindo na tradução de endereços IP privados para públicos (e vice-versa) nos pacotes que transitam entre a rede interna e a rede externa.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO (Cebraspe 2025). Definição exata de NAT; na variante PAT/NAPT (NAT Overload), múltiplos hosts privados compartilham 1 único IP público usando portas TCP/UDP distintas.",
            "board": "CEBRASPE",
            "organ": "Concurso Público (TI)",
            "role": "Analista / Perito",
            "year": 2025,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-04",
            "code": "G5",
            "day": 3,
            "topicCode": "G",
            "type": "ce",
            "prompt": "O ataque de ARP Spoofing consiste em inundar a tabela CAM de um switch com milhares de endereços MAC aleatórios até esgotar sua memória, forçando o switch a operar como um hub.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO. Pegadinha cirúrgica do Cebraspe! O ataque descrito no enunciado é o MAC FLOODING (esgotamento da tabela CAM do switch). Já o ARP Spoofing/Poisoning envia respostas ARP falsas para envenenar o cache ARP dos hosts e realizar Man-in-the-Middle (MitM).",
            "board": "CEBRASPE (adaptada)",
            "organ": "Polícia Federal / Perito",
            "role": "Perito Criminal Federal",
            "year": 2023,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-05",
            "code": "F5",
            "day": 3,
            "topicCode": "F",
            "type": "ce",
            "prompt": "Os protocolos DNS e DHCP pertencem à camada de transporte do modelo TCP/IP, pois dependem diretamente do protocolo UDP para entregar suas mensagens na rede.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO (SEMA-AM 2026 / Cebraspe). Tanto o DNS (porta 53) quanto o DHCP (portas 67/68) são protocolos da CAMADA DE APLICAÇÃO. Usar UDP na camada inferior não muda a camada funcional do protocolo.",
            "board": "CEBRASPE (adaptada)",
            "organ": "SEMA-AM",
            "role": "Analista / TI",
            "year": 2026,
            "confidence": "Blog",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-06",
            "code": "G6",
            "day": 3,
            "topicCode": "G",
            "type": "ce",
            "prompt": "Durante uma análise forense de tráfego de rede com a ferramenta Wireshark, um usuário comum sem privilégios administrativos pode configurar livremente a interface de rede em modo promíscuo para capturar pacotes destinados a outros hosts da LAN.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "E",
            "explanation": "ERRADO (padrão Cebraspe Perito). Colocar uma placa de rede em modo promíscuo e acessar drivers/sockets brutos de captura no Wireshark ou tcpdump exige privilégios administrativos (root no Linux / Administrador no Windows).",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-07",
            "code": "F6",
            "day": 3,
            "topicCode": "F",
            "type": "mc",
            "prompt": "Na investigação de um incidente envolvendo envio de e-mails fraudulentos e resolução reversa de endereços IP suspeitos, um perito precisa consultar, respectivamente, o servidor de e-mail oficial do domínio, o endereço IPv6 do servidor e o nome de domínio associado a um endereço IP específico. Quais registros DNS ele deve consultar nessa ordem?",
            "baseText": "",
            "options": [
                {"key": "A", "text": "MX, A e CNAME."},
                {"key": "B", "text": "MX, AAAA e PTR."},
                {"key": "C", "text": "TXT, AAAA e NS."},
                {"key": "D", "text": "SMTP, AAAA e PTR."},
                {"key": "E", "text": "NS, A e PTR."},
            ],
            "answer": "B",
            "explanation": "GABARITO B. MX (Mail Exchange) = servidor de e-mail; AAAA = resolução para IPv6 (A é IPv4); PTR (Pointer) = resolução reversa (IP → nome de domínio). Obs.: SMTP não é registro DNS.",
            "board": "Autoral (estilo Cebraspe/FGV)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-08",
            "code": "G7",
            "day": 3,
            "topicCode": "G",
            "type": "ce",
            "prompt": "No estabelecimento de túneis VPN com IPSec utilizando IKE, a negociação ocorre em duas fases — a primeira cria um canal seguro de gerenciamento (ISAKMP SA) e a segunda negocia os parâmetros de proteção dos dados (IPsec SA) —, sendo o protocolo ESP responsável por prover confidencialidade ao tráfego.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Padrão exato de cobrança de Perito Criminal do Cebraspe: IKE opera em 2 fases (Fase 1 gerência / Fase 2 túnel de dados IPsec) e o ESP provê confidencialidade (cifração), além de integridade e anti-replay.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-09",
            "code": "D4",
            "day": 3,
            "topicCode": "D",
            "type": "ce",
            "prompt": "O comando traceroute (ou tracert no Windows) descobre o caminho até um destino enviando pacotes com valores crescentes no campo TTL (ou Hop Limit) para provocar respostas ICMP Time Exceeded de cada roteador intermediário.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. O traceroute envia pacotes começando com TTL = 1, depois 2, 3... Cada roteador decrementa o TTL; quando chega a 0, descarta o pacote e retorna uma mensagem ICMP Time Exceeded, revelando seu IP no trajeto.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
        {
            "id": "rd-q-d03-10",
            "code": "E3",
            "day": 3,
            "topicCode": "E",
            "type": "ce",
            "prompt": "Diferentemente do HTTP/2, que realiza multiplexação de fluxos sobre uma única conexão TCP, o HTTP/3 utiliza o protocolo QUIC sobre UDP, incorporando criptografia TLS 1.3 e mitigando o problema de bloqueio de linha de frente (Head-of-Line Blocking) da camada de transporte.",
            "baseText": "",
            "options": [{"key": "C", "text": "Certo"}, {"key": "E", "text": "Errado"}],
            "answer": "C",
            "explanation": "CERTO. Evolução super cobrada em provas recentes (2024–2026): HTTP/2 roda sobre TCP (onde a perda de 1 pacote TCP ainda trava todos os streams daquela conexão); o HTTP/3 migra para QUIC sobre UDP, com streams independentes e TLS 1.3 obrigatório.",
            "board": "Autoral (estilo Cebraspe)",
            "organ": "Simulado PC-TO",
            "role": "Perito Oficial",
            "year": 2026,
            "confidence": "Autoral",
            "examUrl": "",
            "lawWarning": "",
        },
    ]

    return {
        "id": "redes",
        "slug": "redes",
        "name": "Redes de Computadores",
        "shortName": "Redes",
        "icon": "Network",
        "color": "emerald",
        "order": 3,
        "envios": envios,
        "topicCodes": topic_codes,
        "summarySections": summary_sections,
        "questions": questions,
        "drills": drills,
        "memoryTables": memory_tables,
    }


def main():
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    redes = build_redes_subject()

    subjects = data.get("subjects", [])
    idx = next((i for i, s in enumerate(subjects) if s.get("id") == "redes"), None)
    if idx is not None:
        subjects[idx] = redes
    else:
        subjects.append(redes)

    data["subjects"] = subjects
    data["generatedAt"] = datetime.now(timezone.utc).isoformat()
    SEED_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"OK: 'redes' salva em {SEED_PATH.name} "
        f"({len(redes['summarySections'])} seções, "
        f"{len(redes['memoryTables'])} tabelas flash, "
        f"{len(redes['drills'])} treinos, "
        f"{len(redes['questions'])} questões)"
    )


if __name__ == "__main__":
    main()
