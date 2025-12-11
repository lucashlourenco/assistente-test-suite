from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

def setup_driver():
    chrome_options = Options()
    # Caminhos padrões no Raspberry Pi OS
    chrome_options.binary_location = "/usr/bin/chromium-browser"
    
    # Argumentos essenciais para rodar no Pi sem crashar
    chrome_options.add_argument("--headless") # Roda sem abrir janela (necessário se via SSH)
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage") # Evita erro de memória compartilhada
    chrome_options.add_argument("--disable-gpu")
    
    # Apontando para o driver instalado via apt
    service = Service("/usr/bin/chromedriver")
    
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

# Teste simples
if __name__ == "__main__":
    driver = setup_driver()
    try:
        # Substitua pela URL do seu front-end (ex: http://localhost:3000)
        driver.get("http://localhost:5005") 
        print(f"Título da página capturado: {driver.title}")
    finally:
        driver.quit()