# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Admnistração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# Smart Irrigation System Based on Soil Sensors and Weather API (ESP32/Wokwi)

## Members:
- Vinicius Salvador

## Professors:

### Tutor
- Sabrina Otoni
### Coordinator
- André Godoi Chiovato


## Description

This academic project implements a smart irrigation system that optimizes water usage and protects crop health by combining soil moisture readings, soil quality indicators (pH and NPK levels) and weather forecast data from an external API.

The system is split into two parts: an ESP32 microcontroller running in the Wokwi simulator, written in C++, and a Python script that queries the OpenWeatherMap API for rainfall forecasts.

The ESP32 firmware, in src/sensor.ino, reads soil humidity from a DHT22 sensor and soil pH from an LDR sensor, then applies four decision rules to control an irrigation relay:

1. Hysteresis control: irrigation turns on when humidity drops below a low threshold (moistureOnThreshold) and turns off once it reaches a high threshold (moistureOffThreshold).
2. Crop selection: humidity and pH thresholds are adjusted for the selected crop, soy or rice.
3. Nutrient quality gate: irrigation is blocked if nitrogen, phosphorus or potassium are reported missing, and its duration is shortened if pH falls outside the ideal range for the crop.
4. Weather gate: irrigation is suspended whenever rain is forecast, preventing water waste and soil oversaturation.

Since the DHT22, LDR and buttons are simulated in Wokwi, the operator interacts with sliders and buttons to reproduce field conditions and observe the relay and serial log react in real time.

A companion Python script, src/weather_fetcher.py, reads the OpenWeatherMap API key from an environment variable and evaluates the rainfall forecast for the next hours, returning a block code that the operator manually applies in the Wokwi simulation through the rain forecast button.

Beyond the embedded simulation, the project stores historical sensor readings in a SQLite database, defined in src/database/schema.sql, with scripts to generate synthetic data (generate_data.py) and inspect stored records (view_data.py). This data feeds a machine learning pipeline, trained in notebooks/ml-model-prediction.ipynb with a Random Forest model, that predicts the irrigation volume required and estimates crop yield.

Finally, a Streamlit application, src/streamlit/app.py, exposes an interactive dashboard with an overview page, temporal and correlation heatmaps, advanced 3D analyses and a predictions page where the trained model can be queried interactively.

## Folder structure

Among the files and folders present in the root of the project, the following are defined:

- docs: images used in the project documentation, such as the sensor wiring picture referenced below.

- notebooks: Jupyter notebooks for exploratory data analysis and machine learning model training.

- src: all the source code developed for the project.
  - sensor.ino: ESP32 firmware that reads the sensors and controls the irrigation relay.
  - weather_fetcher.py: script that queries the OpenWeatherMap API for rainfall forecasts.
  - database/: SQLite schema and scripts to generate and inspect sensor data.
  - streamlit/: Streamlit dashboard used to explore data and run ML predictions.

- diagram.json: Wokwi circuit diagram for the simulated ESP32 setup.

- platformio.ini: PlatformIO configuration used to compile the firmware.

- wokwi.toml: Wokwi simulator configuration pointing to the compiled firmware.

- pyproject.toml: Poetry project definition and Python dependencies.

- .env.example: template for the environment variables required by the Python scripts.

- README.md: file that serves as a guide and general explanation about the project (the one you are currently reading).

Note: the data/ folder (SQLite database) and src/models/ (trained model artifacts) are generated locally by the scripts and notebooks below and are not versioned in this repository, see .gitignore.

## Sensor and simulation overview (Wokwi)

The ESP32 interacts with the following components in the simulated environment:

| Component | ESP32 pin | Role in the project | User action to simulate |
| :--- | :--- | :--- | :--- |
| DHT22 | 4 | Simulates soil moisture. | Use the slider on the DHT22 component. |
| LDR | 35 (ADC) | Simulates soil pH. | Use the slider on the LDR component. |
| Buttons N, P, K | 14, 27, 26 | Simulate a missing nutrient (NPK block). | Press and hold the button to block irrigation. |
| Rain forecast button | 33 | Simulates the weather API block signal. | Press and hold this button when the Python script reports a block code (1 or 2). |
| Relay | 25 | Irrigation pump actuator. | The LED turns on while irrigation is active. |

![](/docs/sensor.png)

## How to run the code

### Prerequisites

- Python 3.11.9 and Poetry, to manage the Python dependencies.
- PlatformIO (VS Code extension or CLI), to compile the ESP32 firmware.
- A Wokwi account or the Wokwi VS Code extension, to run the simulation.
- An OpenWeatherMap API key.

### Steps

1. Clone the repository and install the Python dependencies:
    ```bash
    poetry install
    ```

2. Copy .env.example to .env and set OWM_API_KEY with your OpenWeatherMap API key.

3. Open the project in Wokwi. diagram.json and wokwi.toml already point to the PlatformIO build, so building the firmware and starting the simulation is enough. Adjust the DHT22 and LDR sliders and release the NPK and rain buttons to reach a condition where irrigation turns on.

4. Run the weather script, informing the city and the forecast window in hours when prompted:
    ```bash
    poetry run python src/weather_fetcher.py
    ```
    The script prints a block code, 0 for no rain, 1 or 2 for rain, that should be applied by pressing or releasing the rain forecast button (pin 33) in Wokwi.

5. Generate synthetic historical data:
    ```bash
    poetry run python src/database/generate_data.py
    ```

6. Train the machine learning model:
    ```bash
    poetry run jupyter notebook notebooks/ml-model-prediction.ipynb
    ```

7. Launch the analysis dashboard:
    ```bash
    poetry run streamlit run src/streamlit/app.py
    ```

## Release history

* 0.2.0 - 30/11/2025
    * Added SQLite database integration and data generation scripts
    * Added the Random Forest machine learning model and training notebook
    * Added the Streamlit dashboard (overview, heatmaps, analysis and predictions pages)
* 0.1.0 - 15/10/2025
    * Initial ESP32 firmware with hysteresis, crop selection, NPK gate and weather gate
    * Initial Wokwi simulation setup and weather fetcher script

## License

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">FIAP GIT MODEL</a> by <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> is licensed under <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
