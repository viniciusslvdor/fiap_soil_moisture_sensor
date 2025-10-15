import time
import sys
import os

from pyowm import OWM
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("OWM_API_KEY")
COUNTRY_CODE = "BR"

try:
    owm = OWM(API_KEY) 
    mgr = owm.weather_manager()
    print("PyOWM inicializado com sucesso.")
except Exception as e:
    print(f"ERRO DE INICIALIZACAO: PyOWM falhou ao iniciar. Erro: {e}")
    sys.exit(1)


def determine_rain_code(forecast_list, city_name):
    """
    Analisa os objetos de previsão do PyOWM e retorna um código de bloqueio.
    0 = Sem chuva prevista.
    1 = Chuva Leve (Precipitação total > 0mm e < 5mm).
    2 = Chuva Forte (Precipitação total >= 5mm ou condição de tempestade).
    """
    total_rain = 0.0
    is_storm_or_heavy = False
    
    for weather in forecast_list:
        rain_dict = weather.rain
        if rain_dict and '3h' in rain_dict:
            total_rain += rain_dict['3h']

        detailed_status = weather.detailed_status.lower()
        if 'thunderstorm' in detailed_status or 'heavy intensity rain' in detailed_status:
             is_storm_or_heavy = True 

    print(f"\n--- Analise da Previsao em {city_name} ---")
    print(f"Slots analisados: {len(forecast_list)}")
    print(f"Chuva total prevista: {total_rain:.2f} mm")
    print(f"Condicao extrema/tempestade: {'SIM' if is_storm_or_heavy else 'NAO'}")
    
    if is_storm_or_heavy or total_rain >= 5.0:
        return 2
    elif total_rain > 0.0:
        return 1
    else:
        return 0

def fetch_and_print_code(city_name: str, hours_to_analyze: int) -> int:
    """
    Busca a API e imprime o código de bloqueio.
    """
    forecast_slots = max(1, round(hours_to_analyze / 3)) 

    print(f"\nBuscando previsão para '{city_name}' ({hours_to_analyze}h = {forecast_slots} slots de 3h)...")

    try:
        forecast_object = mgr.forecast_at_place(f'{city_name},{COUNTRY_CODE}', '3h')
        
        forecast_list = forecast_object.forecast.weathers[:forecast_slots]
        if not forecast_list:
             print("ERRO DE DADOS: Nenhuma previsão de clima futura retornada.")
             return 0

        rain_code = determine_rain_code(forecast_list, city_name)
        
        print("\n=============================================")
        print(f"CODIGO PARA INJETAR NO WOKWI (Bloqueio da Irrigacao): {rain_code}")
        print("=============================================")
        return rain_code

    except Exception as e:
        print(f"ERRO GERAL: Falha ao buscar dados da API. Retornando código 0 (Seguro).")
        print(f"Detalhes do erro: {e}")
        return 0

def main_loop():
    """
    Lógica principal para interagir com o usuário.
    """
    city_name = input("Digite o NOME da cidade (ex: Curitiba): ").strip()
    
    while True:
        try:
            hours_input = input("Quantas HORAS de previsão devem ser analisadas? ").strip()
            hours_to_analyze = int(hours_input)
            if hours_to_analyze <= 0:
                print("Por favor, insira um número de horas positivo.")
                continue
            break
        except ValueError:
            print("Entrada inválida. Por favor, insira um número inteiro.")
            
    fetch_and_print_code(city_name, hours_to_analyze)

    while True:
        time.sleep(300)
        print("\n--- ATUALIZANDO PREVISÃO ---")
        fetch_and_print_code(city_name, hours_to_analyze)

if __name__ == "__main__":
    main_loop()