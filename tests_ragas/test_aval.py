import os
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from datasets import Dataset

# Você precisará da chave da OpenAI para o Ragas funcionar como avaliador
os.environ["OPENAI_API_KEY"] = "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"

def test_ragas_basic():
    # Dados de exemplo (Isso viria dos logs do seu Rasa)
    data = {
        'question': ['Como eu reseto minha senha?'],
        'contexts': [['Para resetar a senha, clique em "esqueci a senha" na tela de login.']],
        'answer': ['Vá para a tela de login e clique em esqueci minha senha.']
    }
    
    dataset = Dataset.from_dict(data)
    
    results = evaluate(
        dataset=dataset,
        metrics=[faithfulness, answer_relevancy]
    )
    
    print(results)

if __name__ == "__main__":
    test_ragas_basic()