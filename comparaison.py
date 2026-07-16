import sys
import os
import pandas as pd

# ============================================================
# CONFIGURATION - Chemins relatifs à l'exécutable
# ============================================================

# ✅ Détection automatique du dossier de l'exécutable
if getattr(sys, 'frozen', False):
    # Mode exécutable PyInstaller
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Mode script Python normal
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Calcul du dossier contenant les fichiers Excel :
# - si le script est déjà dans un dossier nommé 'dossierray', on l'utilise directement
# - sinon on ajoute un sous-dossier 'dossierray' (compatibilité avec l'exécutable)
if os.path.basename(BASE_DIR).lower() == "dossierray":
    DOSSIER = BASE_DIR
else:
    DOSSIER = os.path.join(BASE_DIR, "dossierray")

FICHIER_A        = os.path.join(DOSSIER, "test.xlsx")
FICHIER_B        = os.path.join(DOSSIER, "test2.xlsx")
FICHIER_SORTIE_A = os.path.join(DOSSIER, "differences_A_only.xlsx")
FICHIER_SORTIE_B = os.path.join(DOSSIER, "differences_B_only.xlsx")
FICHIER_SORTIE   = os.path.join(DOSSIER, "differences_resultat.xlsx")
FICHIER_COMMUNS  = os.path.join(DOSSIER, "valeurs_communes.xlsx")

# Noms des colonnes
COL_DATE    = "Date de transaction"
COL_MONTANT = "Montant en devise compte"

# ============================================================
# CHARGEMENT DES FICHIERS
# ============================================================

def afficher_progression(etape, total, message):
    pourcentage = int(etape / total * 100)
    barre = "#" * (pourcentage // 5) + "-" * (20 - (pourcentage // 5))
    print(f"[{barre}] {pourcentage:3d}% - {message}", end="\r", flush=True)


def charger_fichier(chemin, nom):
    try:
        print(f"📥 Début du chargement du fichier {nom}...")
        afficher_progression(1, 4, "Ouverture du fichier")
        df = pd.read_excel(chemin, header=0, usecols=[0, 1], names=[COL_DATE, COL_MONTANT])

        afficher_progression(2, 4, "Conversion des dates")
        df[COL_DATE] = pd.to_datetime(df[COL_DATE], dayfirst=True, errors="coerce")

        afficher_progression(3, 4, "Conversion des montants")
        df[COL_MONTANT] = pd.to_numeric(
            df[COL_MONTANT].astype(str).str.replace(" ", "").str.replace(",", "."),
            errors="coerce"
        )

        afficher_progression(4, 4, "Finalisation")
        print()
        print(f"✅ Fichier {nom} chargé : {len(df)} lignes")
        return df
    except FileNotFoundError:
        print(f"❌ Fichier introuvable : {chemin}")
        return None


df_A = charger_fichier(FICHIER_A, "A")
df_B = charger_fichier(FICHIER_B, "B")

if df_A is None or df_B is None:
    input("\nAppuyez sur Entrée pour quitter...")  # ✅ Pause avant fermeture
    sys.exit(1)                                    # ✅ Remplacement de exit()

# ============================================================
# COMPARAISON
# ============================================================

# Arrondi pour éviter les erreurs de virgule flottante
df_A[COL_MONTANT] = df_A[COL_MONTANT].round(2)
df_B[COL_MONTANT] = df_B[COL_MONTANT].round(2)

# Fusion sur Date + Montant pour trouver les différences
merged = pd.merge(
    df_A, df_B,
    on=[COL_DATE, COL_MONTANT],
    how="outer",
    indicator=True
)

# Lignes présentes UNIQUEMENT dans A
only_in_A = merged[merged["_merge"] == "left_only"][[COL_DATE, COL_MONTANT]].copy()
only_in_A["Source"] = "Fichier A uniquement"

# Lignes présentes UNIQUEMENT dans B
only_in_B = merged[merged["_merge"] == "right_only"][[COL_DATE, COL_MONTANT]].copy()
only_in_B["Source"] = "Fichier B uniquement"

# Lignes présentes dans les deux fichiers
common_in_both = merged[merged["_merge"] == "both"][[COL_DATE, COL_MONTANT]].copy()
common_in_both["Source"] = "Commun aux deux fichiers"

# Combinaison des différences
differences = pd.concat([only_in_A, only_in_B]).sort_values(COL_DATE)

# Fonction utilitaire pour ajouter une ligne de total en fin de tableau
def ajouter_ligne_total(df, label_total):
    if df.empty:
        return df
    total_sum = df[COL_MONTANT].sum()
    total_row = pd.DataFrame([
        {COL_DATE: "", COL_MONTANT: total_sum, "Source": label_total}
    ])
    return pd.concat([df, total_row], ignore_index=True)

# Tableaux avec ligne de total
only_in_A_with_total      = ajouter_ligne_total(only_in_A, "TOTAL A")
only_in_B_with_total      = ajouter_ligne_total(only_in_B, "TOTAL B")
differences_with_total    = ajouter_ligne_total(differences, "TOTAL")

# ============================================================
# AFFICHAGE DES RÉSULTATS
# ============================================================
print("\n" + "="*60)
print("       📊 DIFFÉRENCES ENTRE FICHIER A ET FICHIER B")
print("="*60)

if differences.empty:
    print("✅ Aucune différence trouvée. Les deux fichiers sont identiques.")
else:
    print(f"⚠️  {len(differences)} ligne(s) différente(s) trouvée(s) :\n")
    print(differences_with_total.to_string(index=False))

    if not only_in_A.empty:
        only_in_A_with_total.to_excel(FICHIER_SORTIE_A, index=False)
        print(f"\n💾 Résultats uniquement dans A exportés dans : {FICHIER_SORTIE_A}")
    else:
        print("\nℹ️  Pas de lignes uniquement dans A.")

    if not only_in_B.empty:
        only_in_B_with_total.to_excel(FICHIER_SORTIE_B, index=False)
        print(f"💾 Résultats uniquement dans B exportés dans : {FICHIER_SORTIE_B}")
    else:
        print("ℹ️  Pas de lignes uniquement dans B.")

    if not common_in_both.empty:
        common_in_both.to_excel(FICHIER_COMMUNS, index=False)
        print(f"💾 Valeurs communes exportées dans : {FICHIER_COMMUNS}")
    else:
        print("ℹ️  Pas de valeurs communes trouvées.")

    differences_with_total.to_excel(FICHIER_SORTIE, index=False)
    print(f"\n💾 Tous les résultats exportés dans : {FICHIER_SORTIE}")

print("="*60)
input("\nAppuyez sur Entrée pour quitter...")  # ✅ Pause avant fermeture
