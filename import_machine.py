import machine
import time
import json
import sys
import uselect
import os
from can import CAN  # Utilise votre fichier can.py

# ==========================================
# 1. INITIALISATION DE L'INTERACTION TERMINAL
# ==========================================
spoll = uselect.poll()
spoll.register(sys.stdin, uselect.POLLIN)

def verifier_clavier(mode_actuel):
    if spoll.poll(0): 
        commande = sys.stdin.read(1).upper()
        if commande == 'C':
            print("\n>>> [CHANGEMENT DE MODE] : Bascule en mode CHARGE <<<\n")
            return "CHARGE"
        elif commande == 'D':
            print("\n>>> [CHANGEMENT DE MODE] : Bascule en mode DÉCHARGE <<<\n")
            return "DECHARGE"
    return mode_actuel

# ==========================================
# 2. GESTION DE LA MÉMOIRE DE COUPURE (FLASH)
# ==========================================
FICHIER_SAUVEGARDE = "last_time.txt"

def sauvegarder_derniere_heure(horodatage):
    try:
        with open(FICHIER_SAUVEGARDE, "w") as f:
            f.write(horodatage)
    except:
        pass

def charger_derniere_heure():
    try:
        if FICHIER_SAUVEGARDE in os.listdir():
            with open(FICHIER_SAUVEGARDE, "r") as f:
                return f.read().strip()
    except:
        pass
    return "2026-07-28T15:14:00Z"

# ==========================================
# 3. INITIALISATION DE L'UART POUR ER2
# ==========================================
uart_vers_er2 = machine.UART(1, baudrate=115200, tx=machine.Pin(8), rx=machine.Pin(9))

# ==========================================
# 4. CONFIGURATION DU MODULE RTC (I2C0)
# ==========================================
i2c = machine.I2C(0, sda=machine.Pin(4), scl=machine.Pin(5), freq=100000)
RTC_ADDR = 0x51

def bcd_to_dec(bcd):
    return (bcd >> 4) * 10 + (bcd & 0x0F)

def dec_to_bcd(dec):
    return ((dec // 10) << 4) | (dec % 10)

def lire_horodatage():
    try:
        donnees = i2c.readfrom_mem(RTC_ADDR, 0x04, 7)
        h = "20{:02d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(
            bcd_to_dec(donnees[6]), bcd_to_dec(donnees[5] & 0x1F), bcd_to_dec(donnees[3] & 0x3F),
            bcd_to_dec(donnees[2] & 0x3F), bcd_to_dec(donnees[1] & 0x7F), bcd_to_dec(donnees[0] & 0x7F)
        )
        sauvegarder_derniere_heure(h)
        return h
    except:
        return charger_derniere_heure()

def regler_horloge(h, m, s, j, mo, a):
    try:
        buffer = bytearray([dec_to_bcd(s), dec_to_bcd(m), dec_to_bcd(h), dec_to_bcd(j), 0x00, dec_to_bcd(mo), dec_to_bcd(a)])
        i2c.writeto_mem(RTC_ADDR, 0x04, buffer)
    except Exception:
        print("Impossible d'écrire sur le module RTC.")

# ==============================================================================
# ALGORITHME DE SYNCHRONISATION AUTOMATIQUE SUR L'HEURE DE L'ÉCRAN (PC)
# ==============================================================================
try:
    t_pc = time.localtime()
    if t_pc[0] >= 2026:
        annee_2chiffres = t_pc[0] % 100
        regler_horloge(t_pc[3], t_pc[4], t_pc[5], t_pc[2], t_pc[1], annee_2chiffres)
        print(">>> [RTC SYNCHRONISÉ] : L'heure du PC a été injectée avec succès ! <<<")
except:
    print("Mode autonome : Lecture directe de la pile du module RTC.")


# ==========================================
# 5. CONFIGURATION DU BUS CAN (PIO)
# ==========================================
can_bus = CAN(can_id=1, tx_pin=14, rx_pin=15, baudrate=500000)

# ==========================================
# 6. VARIABLES INITIALES DE LA BATTERIE
# ==========================================
mode = "DECHARGE" 
tension = 48.0   
courant = -10.2  
soc = 80         
temperature = 25.0

# Initialisation des mémoires de filtres d'envoi
dernier_envoi_timestamp = 0
INTERVALLE_FILTRE = 300  
derniere_tension_envoyee = None
dernier_courant_envoye = None
dernier_soc_envoye = None
derniere_temp_envoyee = None

print("="*60)
print("SIMULATEUR DE BATTERIE INTELLIGENT OMEGA POWER")
print("Synchronisation PC automatique active | Filtre 5 min opérationnel")
print("="*60)

# ==========================================
# 7. BOUCLE PRINCIPALE SIMULATION
# ==========================================
while True:
    mode = verifier_clavier(mode)
    
    # --- PHYSIQUE DYNAMIQUE DE LA BATTERIE ---
    if mode == "DECHARGE":
        courant = -12.5 
        tension = max(42.0, tension - 0.05) 
        if tension < 45.0 and soc > 0:
            soc -= 1 
        temperature = min(45.0, temperature + 0.1) 
        
    elif mode == "CHARGE":
        courant = 15.0 
        tension = min(54.6, tension + 0.08) 
        if tension > 48.0 and soc < 100:
            soc += 1 
        temperature = max(22.0, temperature - 0.05) 
        
    # Envoi physique sur le bus CAN local
    id_trame = 0x100
    t_enc = int(tension * 10)
    c_enc = int((courant + 100) * 10)
    donnees_can = [t_enc >> 8, t_enc & 0xFF, c_enc >> 8, c_enc & 0xFF, soc, int(temperature), 0x00, 0x00]
    
    try:
        can_bus.send(id_trame, donnees_can)
    except Exception as e:
        print("Erreur physique CAN :", e)

    # Récupération de l'horodatage sécurisé
    temps_realise = lire_horodatage()

    # --- ALGORITHME D'OPTIMISATION DE STOCKAGE ---
    temps_actuel = time.time()
    
    # Vérification des changements de valeurs
    valeurs_identiques = (round(tension, 1) == erniere_tension_envoyee if 'erniere_tension_envoyee' in locals() else (
                          round(tension, 1) ==代_tension_envoyee if '代_tension_envoyee' in locals() else False))
    
    valeurs_identiques = (round(tension, 1) == disponible_V_envoyee if 'disponible_V_envoyee' in locals() else (
                          round(tension, 1) == derniere_tension_envoyee and 
                          round(courant, 1) == dernier_courant_envoye and 
                          soc == dernier_soc_envoye and
                          round(temperature, 1) == derniere_temp_envoyee))
    
    temps_ecoule = temps_actuel - dernier_envoi_timestamp
    
    # Formatage visuel propre des 8 octets CAN en Hexadécimal pour l'affichage
    donnees_can_hex = [ "0x{:02X}".format(b) for b in donnees_can ]
    
    # RÈGLE : Transmission à ER2 si changement OU si 5 minutes sont passées
    if not valeurs_identiques or temps_ecoule >= INTERVALLE_FILTRE:
        
        # Enregistrement des états actuels
        derniere_tension_envoyee = round(tension, 1)
        dernier_courant_envoye = round(courant, 1)
        dernier_soc_envoye = soc
        derniere_temp_envoyee = round(temperature, 1)
        dernier_envoi_timestamp = temps_actuel
        
        # Assemblage JSON
        dictionnaire_json = {
            "timestamp": temps_realise,
            "device_id": "OMEGA_BATT_01",
            "mode": mode,
            "telemetry": {
                "voltage_V": round(tension, 2),
                "current_A": round(courant, 2),
                "soc_percent": soc,
                "temp_degC": round(temperature, 1)
            }
        }
        
        message_json = json.dumps(dictionnaire_json)
        uart_vers_er2.write(message_json + "\n")
        
        statut_envoi = "[ÉMISSION UART - Envoyé]"
        log_json = "\n   └─► JSON TRANSMIS : {}".format(message_json)
    else:
        statut_envoi = "[FILTRÉ - Économie de stockage]"
        log_json = ""

    # Affichage clair et exhaustif des deux trames dans la console Thonny
    print("[{}] Mode: {} | V: {}V | T: {}°C | TRAME CAN (ID {}): {} -> {}".format(
        temps_realise, mode, round(tension, 2), round(temperature, 1), hex(id_trame), donnees_can_hex, statut_envoi
    ))
    if log_json:
        print(log_json)
    
    time.sleep(1.0)

