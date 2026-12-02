"""Gera os arquivos de legenda (legendas/<IDIOMA>-<tipo>-<n>.txt).

Tipos: salao, clinica, barbearia. 3 versoes por tipo e idioma.
O Instagram aceita no maximo 5 hashtags por post.
"""
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "legendas"

LOCAL = {"BR": "📍 Brasil", "ES": "📍 España", "EN": "📍 United States"}

CTA = {
    "BR": "👉 Chama no direct ou acesse wattentia.org",
    "ES": "👉 Escríbenos por DM o visita wattentia.org",
    "EN": "👉 Send us a DM or visit wattentia.org",
}

TAGS = {
    "BR": {
        "salao": "#salaodebeleza #beleza #mulheres #autoestima #WattentIA",
        "clinica": "#clinicadeestetica #estetica #mulheres #autocuidado #WattentIA",
        "barbearia": "#barbearia #barba #homens #cabelomasculino #WattentIA",
    },
    "ES": {
        "salao": "#salondebelleza #belleza #mujeres #autoestima #WattentIA",
        "clinica": "#clinicaestetica #estetica #mujeres #autocuidado #WattentIA",
        "barbearia": "#barberia #barba #hombres #cortedepelo #WattentIA",
    },
    "EN": {
        "salao": "#hairsalon #beauty #women #selfcare #WattentIA",
        "clinica": "#medspa #skincare #women #selfcare #WattentIA",
        "barbearia": "#barbershop #beard #men #menshair #WattentIA",
    },
}

TEXTOS = {
    "BR": {
        "salao": [
            "Mão na tinta e o celular apitando sem parar? 💇‍♀️\nO Wattent IA responde suas clientes no WhatsApp na hora, mostra seus serviços e marca o horário direto na sua agenda.\nVocê cuida do cabelo. A gente cuida do atendimento. 💛",
            "Seu salão lotado e mesmo assim cliente perdida no WhatsApp? 📱\nCom o Wattent IA, toda mensagem é respondida, de dia ou de madrugada, e o horário já cai marcado na agenda.\nMais clientes, menos correria. ✨",
            "Cliente que não recebe resposta marca em outro salão. 😬\nO Wattent IA atende no WhatsApp em segundos, entende áudio e agenda sozinho.\nSeu salão funcionando até quando você está ocupada. 💛",
        ],
        "clinica": [
            "No meio do procedimento e o WhatsApp não para? ✨\nO Wattent IA responde suas pacientes na hora, tira dúvidas sobre os tratamentos e agenda direto na sua agenda.\nVocê cuida da pele. A gente cuida do atendimento. 💛",
            "Aquela mensagem das 23h perguntando o valor do procedimento… 🌙\nCom o Wattent IA ela recebe resposta na hora, e a avaliação já fica marcada.\nSua clínica atendendo 24h, sem você precisar estar online. ✨",
            "Paciente sem resposta é paciente que vai para a concorrência. 😬\nO Wattent IA atende no WhatsApp, entende áudio, mostra seus tratamentos e agenda sozinho.\nMais agenda cheia, menos estresse. 💛",
        ],
        "barbearia": [
            "Máquina na mão e o celular vibrando no balcão? 💈\nO Wattent IA responde seus clientes no WhatsApp na hora e marca o corte direto na agenda.\nVocê cuida do corte. A gente cuida do atendimento. 🔥",
            "Sexta-feira, barbearia cheia e o WhatsApp explodindo? 📱\nCom o Wattent IA, todo cliente recebe resposta e escolhe o horário sozinho.\nCadeira sempre ocupada, sem você largar a navalha. 💈",
            "Cliente que espera resposta vai cortar em outro lugar. 😬\nO Wattent IA atende no WhatsApp em segundos, entende áudio e agenda o horário.\nSua barbearia trabalhando até quando você está no corte. 🔥",
        ],
    },
    "ES": {
        "salao": [
            "¿Manos con tinte y el celular sonando sin parar? 💇‍♀️\nWattent IA responde a tus clientas en WhatsApp al instante, muestra tus servicios y agenda la cita directo en tu calendario.\nTú cuidas el cabello. Nosotros, la atención. 💛",
            "¿Salón lleno y aun así clientas perdidas en WhatsApp? 📱\nCon Wattent IA cada mensaje recibe respuesta, de día o de madrugada, y la cita queda agendada.\nMás clientas, menos estrés. ✨",
            "La clienta que no recibe respuesta reserva en otro salón. 😬\nWattent IA atiende en WhatsApp en segundos, entiende audios y agenda solo.\nTu salón funcionando incluso cuando estás ocupada. 💛",
        ],
        "clinica": [
            "¿En medio de un tratamiento y WhatsApp no para? ✨\nWattent IA responde a tus pacientes al instante, resuelve dudas y agenda directo en tu calendario.\nTú cuidas la piel. Nosotros, la atención. 💛",
            "Ese mensaje de las 23h preguntando el precio del tratamiento… 🌙\nCon Wattent IA recibe respuesta al momento y la valoración queda agendada.\nTu clínica atendiendo 24h, sin que tengas que estar conectada. ✨",
            "Paciente sin respuesta es paciente que se va a la competencia. 😬\nWattent IA atiende en WhatsApp, entiende audios, muestra tus tratamientos y agenda solo.\nMás agenda llena, menos estrés. 💛",
        ],
        "barbearia": [
            "¿Máquina en la mano y el celular vibrando en el mostrador? 💈\nWattent IA responde a tus clientes en WhatsApp al instante y agenda el corte directo en tu calendario.\nTú haces el corte. Nosotros, la atención. 🔥",
            "Viernes, barbería llena y WhatsApp explotando. 📱\nCon Wattent IA cada cliente recibe respuesta y elige su horario solo.\nSillas siempre ocupadas, sin soltar la navaja. 💈",
            "El cliente que espera respuesta se corta en otro lugar. 😬\nWattent IA atiende en WhatsApp en segundos, entiende audios y agenda la cita.\nTu barbería trabajando incluso mientras cortas. 🔥",
        ],
    },
    "EN": {
        "salao": [
            "Hands full of color and your phone won't stop buzzing? 💇‍♀️\nWattent IA answers your clients on WhatsApp instantly, shows your services and books straight into your calendar.\nYou take care of the hair. We take care of the rest. 💛",
            "Busy salon and still losing clients in your DMs? 📱\nWith Wattent IA every message gets an answer, day or night, and the appointment is booked automatically.\nMore clients, less chaos. ✨",
            "A client who doesn't get a reply books somewhere else. 😬\nWattent IA answers on WhatsApp in seconds, understands voice notes and books by itself.\nYour salon working even when you're busy. 💛",
        ],
        "clinica": [
            "In the middle of a treatment and WhatsApp won't stop? ✨\nWattent IA answers your clients instantly, handles questions about treatments and books straight into your calendar.\nYou take care of the skin. We take care of the rest. 💛",
            "That 11 PM message asking about prices… 🌙\nWith Wattent IA it gets an instant answer and the consultation is booked.\nYour med spa open 24/7, without you being online. ✨",
            "A client with no reply is a client lost to the competition. 😬\nWattent IA answers on WhatsApp, understands voice notes, shows your treatments and books by itself.\nFuller calendar, less stress. 💛",
        ],
        "barbearia": [
            "Clippers in hand and your phone buzzing on the counter? 💈\nWattent IA answers your clients on WhatsApp instantly and books the cut straight into your calendar.\nYou do the cut. We handle the rest. 🔥",
            "Friday, full shop and WhatsApp blowing up? 📱\nWith Wattent IA every client gets a reply and picks their own time.\nChairs always full, without putting down the razor. 💈",
            "A client left waiting goes to another barber. 😬\nWattent IA answers on WhatsApp in seconds, understands voice notes and books the appointment.\nYour barbershop working even while you're cutting. 🔥",
        ],
    },
}

PASTA.mkdir(exist_ok=True)
n = 0
for lang, tipos in TEXTOS.items():
    for tipo, versoes in tipos.items():
        for i, texto in enumerate(versoes, 1):
            corpo = f"{texto}\n\n{CTA[lang]}\n\n{LOCAL[lang]}\n\n{TAGS[lang][tipo]}\n"
            (PASTA / f"{lang}-{tipo}-{i}.txt").write_text(corpo, encoding="utf-8")
            n += 1
print(n, "legendas geradas")
