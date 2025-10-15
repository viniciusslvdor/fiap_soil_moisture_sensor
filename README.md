# Projeto de Irrigação Inteligente Baseado em Sensores e API Climática (ESP32/Wokwi)

Projeto acadêmico que demonstra um Sistema de Irrigação Inteligente que otimiza o uso da água e garante a saúde da plantação ao considerar a Umidade do Solo, a Qualidade do Solo (pH/NPK) e a Previsão Climática (API).

O sistema é dividido em duas partes: um controlador ESP32 rodando em simulação (C++) e um script Python externo que busca os dados de previsão do tempo.

## 1. Introdução e Funcionalidades Principais

O ESP32 toma decisões de irrigação com base em regras de precisão:

1.  **Histerese:** A irrigação liga em um limite baixo (`moistureOnThreshold`) e desliga em um limite alto (`moistureOffThreshold`).
2.  **Seleção de Cultura:** Os parâmetros de umidade e pH são ajustados para culturas específicas (Soja ou Arroz).
3.  **Controle de Qualidade (NPK/pH):** A irrigação é bloqueada se nutrientes essenciais (NPK) estiverem faltando ou tem sua duração ajustada se o pH estiver fora da faixa ideal.
4.  **Bloqueio Climático (API):** A irrigação é suspensa se houver previsão de chuva, evitando o desperdício de água e o excesso de saturação.

## 2. Estrutura do Repositório

```bash
projeto/
├── docs/                   # Documentação do projeto
├── src/                    # Código fonte
│   ├── sensor.ino          # Lógica do sensor
│   └── weather_fetcher.py  # Consumo da API de clima
│
├── diagram.json            # Diagrama completo do sensor (Formato Wokwi)
├── platformio.toml         # Definição do compilador Arduino + Libs
├── pyproject.toml          # Definição do projeto poetry
└── README.md               # Documentação base
```

## 3. Explicação do Sistema de Sensores e Simulação (Wokwi)

O ESP32 interage com os seguintes componentes no ambiente simulado:

| Componente | Pino do ESP32 | Função no Projeto | Ação do Usuário para Simular |
| :--- | :--- | :--- | :--- |
| **DHT22** | `4` | Simula a Umidade do Solo. | Usar o slider no componente DHT22. |
| **LDR** | `35` (ADC) | Simula o pH do Solo. | Usar o slider no componente LDR. |
| **Botões N, P, K** | `14, 27, 26` | Simulam a FALTA do nutriente (Bloqueio NPK). | Pressionar e segurar o botão para bloquear a irrigação. |
| **Botão PREV CHUVA** | `33` | Simula o dado de Bloqueio da API Climática. | Pressione e segurar este botão quando o script Python indicar um código de bloqueio (1 ou 2). |
| **Relé** | `25` | Atuador da Bomba de Irrigação. | O LED acende quando a irrigação está ativa. |

![](/docs/sensor.png)

## 4. API em Python para Busca dos Dados Meteorológicos

O script `weather_api_interactive_env.py` busca os dados de previsão. A chave de API é lida de uma variável de ambiente para garantir a segurança.

### Lógica de Decisão da API (Python)

O script usa a biblioteca `pyowm` para analisar a previsão de 3 em 3 horas para o período especificado e gera o código de controle:

-   `CODIGO: 0` (Liberado): Nenhuma chuva significativa prevista.
-   `CODIGO: 1` ou `2` (Bloqueio): Chuva prevista (1 para leve, 2 para forte/tempestade).

Este código serve como a instrução que o usuário deve usar para interagir com o botão `PREV CHUVA` no Wokwi.

## 5. Como Executar

Siga os passos abaixo para demonstrar a integração completa.

### 5.1. Pré-requisitos

1.  Ter uma chave de API da OpenWeatherMap.
2.  Instalar o Python e as bibliotecas necessárias:
    ```bash
    pip install pyowm
    ```

### 5.2. Iniciar a Simulação no Wokwi

1.  Abra o projeto Wokwi, verificando se o código C++ (`sensor.ino`) está carregado.
2.  Inicie a simulação.
3.  Ajuste os sliders do DHT22 e LDR e solte os botões NPK e CHUVA para criar uma condição em que a irrigação esteja LIGADA.

### 5.3. Iniciar o Script Python e Obter a Instrução

1.  Abra um terminal no diretório do projeto (após definir a variável `OWM_API_KEY`).
2.  Execute o script Python:
    ```bash
    python weather_api_interactive_env.py
    ```
3.  O script pedirá a cidade (ex: Rio do Sul) e o número de horas a serem analisadas (ex: 12).
4.  O terminal irá imprimir o `CODIGO PARA INJETAR NO WOKWI`.

### 5.4. Ação no Wokwi (Injetando o Dado)

1.  Se o Python retornar `CODIGO: 1` ou `2`:
    * Vá para a simulação do Wokwi e pressione e segure o botão "PREV CHUVA" (Pino 33).
    * Resultado: O sistema detectará o bloqueio e desligará a irrigação, registrando a mensagem no Monitor Serial: `[ACAO] BLOQUEIO ATIVADO -> Desligando Irrigacao Imediatamente.`.

2.  Se o Python retornar `CODIGO: 0`:
    * Solte o botão "PREV CHUVA".
    * Resultado: O sistema retomará a verificação normal de umidade e ligará a irrigação novamente, se necessário.

## Video do Funcionamento do Projeto

[https://www.youtube.com/watch?v=_xT769SWO-Y](https://www.youtube.com/watch?v=_xT769SWO-Y)