import os
import html
from fastapi import FastAPI, Form
from fastapi.responses import Response
from supabase import create_client, Client

app = FastAPI()

# Unganisha na Supabase kupitia Environment Variables
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None

bidhaa_dukani = {
    1: {"jina": "Sabuni ya Asili", "bei": 5000},
    2: {"jina": "Mafuta ya Mwili", "bei": 12000},
    3: {"jina": "Shampoo", "bei": 15000}
}

def onyesha_menyu():
    orodha = "--- KARIBU KWENYE DUKA LETU ---\n"
    for namba, maelezo in bidhaa_dukani.items():
        orodha += f"{namba}. {maelezo['jina']} - TZS {maelezo['bei']}\n"
    orodha += (
        "\nKuagiza, tuma ujumbe kwa mfumo huu:\n"
        "Jina | Eneo | Namba:Idadi\n"
        "Mfano: Zaybat | Zanzibar | 1:3, 3:2"
    )
    return orodha

def tengeneza_risiti(jina_mteja, eneo, orodha_oda, jumla_bidhaa, usafiri, jumla_kuu):
    return (
        f"--- RISITI YA ODA YAKO ---\n"
        f"Mteja: {jina_mteja}\n"
        f"Eneo: {eneo}\n"
        f"Oda yako:\n{orodha_oda.strip()}\n"
        f"Usafiri: TZS {usafiri}\n"
        f"Jumla ya kulipa: TZS {jumla_kuu}\n"
        f"Lipia kupitia Lipa Namba: 554433\n"
        f"Asante! Oda yako imepokelewa."
    )

def chakata_ujumbe_whatsapp(ujumbe_wa_mteja, namba_simu="Haijulikani"):
    if "|" not in ujumbe_wa_mteja:
        return onyesha_menyu()

    try:
        sehemu = ujumbe_wa_mteja.split("|")
        jina_mteja = sehemu[0].strip()
        eneo = sehemu[1].strip()
        oda_zote = sehemu[2].strip().split(",")

        jumla_bidhaa = 0
        jumla_idadi = 0
        orodha_oda = ""

        for kipengele in oda_zote:
            namba_str, idadi_str = kipengele.strip().split(":")
            chaguo = int(namba_str)
            idadi = int(idadi_str)

            if chaguo in bidhaa_dukani:
                bidhaa = bidhaa_dukani[chaguo]["jina"]
                bei = bidhaa_dukani[chaguo]["bei"]
                gharama = idadi * bei
                jumla_bidhaa += gharama
                jumla_idadi += idadi
                orodha_oda += f"- {bidhaa} (x{idadi}): TZS {gharama}\n"

        if jumla_idadi == 0:
            return "Samahani, namba za bidhaa ulizochagua hazipo.\n\n" + onyesha_menyu()

        usafiri = 0 if jumla_idadi >= 5 else 2000
        jumla_kuu = jumla_bidhaa + usafiri

        # Hifadhi oda kwenye jedwali la Supabase
        if supabase:
            try:
                supabase.table("oda_whatsapp").insert({
                    "namba_simu": namba_simu,
                    "jina_mteja": jina_mteja,
                    "eneo": eneo,
                    "maelezo_oda": orodha_oda.strip(),
                    "jumla_malipo": jumla_kuu
                }).execute()
            except Exception as db_err:
                print("Kosa la kuhifadhi Supabase:", db_err)

        return tengeneza_risiti(jina_mteja, eneo, orodha_oda, jumla_bidhaa, usafiri, jumla_kuu)

    except Exception:
        return "Ujumbe haujakaa sawa. Tafadhali fuata mfano huu:\nZaybat | Zanzibar | 1:3, 3:2"

@app.post("/whatsapp")
async def pokea_whatsapp(Body: str = Form(...), From: str = Form("")):
    jibu = chakata_ujumbe_whatsapp(Body, From)
    jibu_salama = html.escape(jibu)
    twiml = f'<?xml version="1.0" encoding="UTF-8"?><Response><Message>{jibu_salama}</Message></Response>'
    return Response(content=twiml, media_type="application/xml")
