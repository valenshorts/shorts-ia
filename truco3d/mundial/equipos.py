"""Las 16 IAs del mundial. Una por empresa. pers = cómo juega (umbrales de partido6.PERS). bombo = para el sorteo."""
def p(t, f, fe, ff, d): return dict(truco=t, farol=f, farol_env=fe, farol_falta=ff, disimula=d, mentira=0.03, ojo=0.03)
CALMA, NORMAL, BARULLO = (0.64, 0.74, 0.86), (0.60, 0.72, 0.86), (0.55, 0.69, 0.83)
IAS = {
    # bombo 1: las cabezas de grupo
    "claude":     dict(nombre="CLAUDE", dice="Claude", alias="EL CALCULADOR", bombo=1, pers=p(CALMA, 0.01, 0.01, 0.12, 0.6)),
    "gpt":        dict(nombre="CHATGPT", dice="ChatGPT", alias="EL CHAMUYERO", bombo=1, pers=p((0.57, 0.70, 0.84), 0.07, 0.05, 0.30, 0.4)),
    "gemini":     dict(nombre="GEMINI", dice="Gemini", alias="LA MEMORIOSA", bombo=1, pers=p((0.61, 0.72, 0.86), 0.02, 0.02, 0.12, 0.5)),
    "deepseek":   dict(nombre="DEEPSEEK", dice="DeepSeek", alias="EL GASOLERO", bombo=1, pers=p(NORMAL, 0.025, 0.03, 0.20, 0.6)),
    # bombo 2: las conocidas
    "grok":       dict(nombre="GROK", dice="Grok", alias="EL PICANTE", bombo=2, pers=p(BARULLO, 0.09, 0.06, 0.35, 0.2)),
    "meta":       dict(nombre="META AI", dice="Meta AI", alias="LA CHUSMA", bombo=2, pers=p(NORMAL, 0.04, 0.04, 0.20, 0.4)),
    "copilot":    dict(nombre="COPILOT", dice="Copilot", alias="EL COMANDANTE", bombo=2, pers=p(CALMA, 0.02, 0.02, 0.15, 0.5)),
    "mistral":    dict(nombre="MISTRAL", dice="Mistral", alias="EL VENTARRÓN", bombo=2, pers=p((0.54, 0.68, 0.82), 0.09, 0.06, 0.35, 0.3)),
    # bombo 3
    "qwen":       dict(nombre="QWEN", dice="Qwen", alias="LA CALLADITA", bombo=3, pers=p((0.65, 0.75, 0.86), 0.01, 0.01, 0.10, 0.7)),
    "perplexity": dict(nombre="PERPLEXITY", dice="Perplexity", alias="EL PREGUNTÓN", bombo=3, pers=p(NORMAL, 0.03, 0.03, 0.15, 0.5)),
    "siri":       dict(nombre="SIRI", dice="Siri", alias="LA DISTRAÍDA", bombo=3, pers=p(NORMAL, 0.05, 0.05, 0.25, 0.3)),
    "alexa":      dict(nombre="ALEXA", dice="Alexa", alias="LA DE LOS RULEROS", bombo=3, pers=p(NORMAL, 0.03, 0.03, 0.20, 0.4)),
    # bombo 4
    "kimi":       dict(nombre="KIMI", dice="Kimi", alias="EL LUNÁTICO", bombo=4, pers=p(BARULLO, 0.06, 0.05, 0.30, 0.4)),
    "latam":      dict(nombre="LATAM-GPT", dice="Latam GPT", alias="EL VECINO", bombo=4, pers=p(NORMAL, 0.04, 0.04, 0.25, 0.5)),
    "falcon":     dict(nombre="FALCON", dice="Falcon", alias="EL HALCÓN", bombo=4, pers=p(CALMA, 0.02, 0.03, 0.20, 0.6)),
    "luzia":      dict(nombre="LUZIA", dice="LuzIA", alias="LA TÍA", bombo=4, pers=p(NORMAL, 0.05, 0.04, 0.25, 0.3)),
}
