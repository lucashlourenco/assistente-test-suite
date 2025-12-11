import unittest
import time
import json
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Nome do arquivo onde salvaremos as conversas para o Ragas
ARQUIVO_DATASET = "dados_para_ragas.json"

class TesteAssistenteFrontend(unittest.TestCase):

    def setUp(self):
        chrome_options = Options()
        chrome_options.binary_location = "/usr/bin/chromium-browser"
        # Mantemos headless para o Pi, mas definimos tamanho de janela para renderizar o Canvas
        chrome_options.add_argument("--headless") 
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service("/usr/bin/chromedriver")
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.url_alvo = "http://localhost:8000" 

    def tearDown(self):
        if self.driver:
            self.driver.quit()

    def salvar_para_ragas(self, pergunta, resposta):
        """Salva o par pergunta/resposta num JSON para avaliação posterior"""
        novo_registro = {
            "question": pergunta,
            "answer": resposta,
            "contexts": ["Contexto simulado ou extraído dos logs do Rasa"] # O Frontend não tem acesso ao contexto real do RASA
        }
        
        dados = []
        if os.path.exists(ARQUIVO_DATASET):
            with open(ARQUIVO_DATASET, "r", encoding="utf-8") as f:
                try:
                    dados = json.load(f)
                except json.JSONDecodeError:
                    pass # Arquivo vazio ou corrompido
        
        dados.append(novo_registro)
        
        with open(ARQUIVO_DATASET, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
        
        print(f"\n[RAGAS] Dados salvos em {ARQUIVO_DATASET}")

    def test_elementos_visuais_novos(self):
        """Verifica se o Avatar 3D e controles novos carregaram"""
        print("\n[TESTE] Verificando Avatar 3D e UI...")
        self.driver.get(self.url_alvo)
        
        # 1. Verifica se o container do avatar existe
        avatar_container = self.driver.find_element(By.ID, "avatar-container")
        self.assertTrue(avatar_container.is_displayed())
        
        # 2. Verifica se o Canvas do Three.js foi injetado dentro do container
        # O Three.js cria um elemento <canvas>
        canvas = avatar_container.find_element(By.TAG_NAME, "canvas")
        self.assertTrue(canvas.is_displayed(), "O Canvas 3D do avatar não foi renderizado!")
        
        # 3. Verifica o botão de pausa (ele começa invisível, display: none)
        btn_pause = self.driver.find_element(By.ID, "pauseBtn")
        # Não verificamos is_displayed() porque ele começa oculto, apenas se existe no DOM
        self.assertIsNotNone(btn_pause)
        
        print("-> Avatar e controles visuais OK.")

    def test_interacao_e_coleta_dados(self):
        """Envia pergunta, valida resposta e SALVA para o Ragas"""
        print("\n[TESTE] Fluxo de Conversa + Coleta de Dados...")
        self.driver.get(self.url_alvo)
        
        wait = WebDriverWait(self.driver, 20) # Aumentei o tempo pois o Rasa pode demorar no Pi
        
        pergunta = "Qual é o site do IFPE?" # Pergunta de teste
        
        # Interação
        self.driver.find_element(By.ID, "prompt").send_keys(pergunta)
        self.driver.find_element(By.ID, "btnEnviar").click()
        
        # Espera sair do status "Processando..."
        try:
            # Espera primeiro aparecer o processando (para garantir que o clique foi)
            wait.until(EC.text_to_be_present_in_element((By.ID, "llmResponse"), "Processando"))
            
            # Agora espera o texto mudar para algo que NÃO seja "Processando..."
            # Como não sabemos a resposta exata, esperamos um tempo ou verificamos mudança de estado
            time.sleep(5) # Delay técnico para o TTS e resposta chegarem
            
            elemento_resposta = self.driver.find_element(By.ID, "llmResponse")
            texto_resposta = elemento_resposta.text
            
            # Validações
            self.assertNotEqual(texto_resposta, "Processando...", "Timeout: O bot não respondeu a tempo.")
            self.assertNotEqual(texto_resposta, "A resposta aparecerá aqui...", "O texto não mudou.")
            
            print(f"-> Bot respondeu: {texto_resposta}")
            
            # === INTEGRAÇÃO RAGAS ===
            # Aqui salvamos o que aconteceu para avaliar depois
            self.salvar_para_ragas(pergunta, texto_resposta)
            
        except Exception as e:
            self.fail(f"Falha na interação: {e}")

if __name__ == "__main__":
    unittest.main()