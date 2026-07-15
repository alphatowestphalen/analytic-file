import pandas as pd
import numpy as np

# ============================================================
# CONFIGURATION - chemins des fichiers Excel de test
# ============================================================
FICHIER_A = "./dist/dossierray/test.xlsx"
FICHIER_B = "./dist/dossierray/test2.xlsx"

# Noms des colonnes utilisés par python.py
COL_DATE = "Date de transaction"
COL_MONTANT = "Montant en devise compte"


def generer_donnees_mock(n=10000, seed=42):
    """Génère deux DataFrame A et B de taille `n` avec montants en Ariary (AR).

    - Les dates sont choisies aléatoirement entre 2025-01-01 et 2026-12-31.
    - `B` est dérivé de `A` avec ~10% de modifications pour créer des différences.
    """
    rng = np.random.default_rng(seed)

    start = pd.to_datetime("2025-01-01")
    end = pd.to_datetime("2026-12-31")
    max_days = (end - start).days

    # Dates aléatoires
    days_a = rng.integers(0, max_days + 1, size=n)
    dates_a = (start + pd.to_timedelta(days_a, unit="D")).strftime("%Y-%m-%d")

    # Montants aléatoires en Ariary (entre 1 000 et 200 000), quelques valeurs négatives
    amounts_a = rng.integers(1000, 200000, size=n)
    signs = rng.choice([1, -1], size=n, p=[0.98, 0.02])
    amounts_a = (amounts_a * signs)

    df_a = pd.DataFrame({COL_DATE: dates_a, COL_MONTANT: amounts_a})

    # Construire B comme copie de A puis modifier ~10% des lignes
    df_b = df_a.copy().reset_index(drop=True)
    m = max(1, int(n * 0.10))
    idxs = rng.choice(n, size=m, replace=False)

    # Pour certains indices, modifier le montant (variation jusqu'à ±5 000 AR)
    delta = rng.integers(-5000, 5000, size=m)
    df_b.loc[idxs, COL_MONTANT] = df_b.loc[idxs, COL_MONTANT].astype(int) + delta

    # Pour une portion, modifier la date aussi
    m_dates = max(1, int(m * 0.3))
    idxs_dates = idxs[:m_dates]
    days_b = rng.integers(0, max_days + 1, size=m_dates)
    df_b.loc[idxs_dates, COL_DATE] = (start + pd.to_timedelta(days_b, unit="D")).strftime("%Y-%m-%d")

    # Mélanger les lignes pour ne pas garder l'alignement
    df_a = df_a.sample(frac=1, random_state=rng.integers(0, 1_000_000)).reset_index(drop=True)
    df_b = df_b.sample(frac=1, random_state=rng.integers(0, 1_000_000)).reset_index(drop=True)

    return df_a, df_b


def enregistrer_fichiers_mock():
    """Crée ou met à jour les fichiers Excel de test A et B."""
    df_A, df_B = generer_donnees_mock()

    df_A.to_excel(FICHIER_A, index=False)
    df_B.to_excel(FICHIER_B, index=False)

    print(f"✅ Fichier créé : {FICHIER_A} ({len(df_A)} lignes)")
    print(f"✅ Fichier créé : {FICHIER_B} ({len(df_B)} lignes)")


if __name__ == "__main__":
    enregistrer_fichiers_mock()
