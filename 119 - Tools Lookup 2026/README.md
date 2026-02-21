# Lookup Tool 2026

Outil en ligne de commande (CLI) en Python pour effectuer des recherches OSINT sur :

- Numéros de téléphone (opérateur, type, validité)
- Emails (validation, délivrabilité, jetable ou non)
- Adresses IP (géolocalisation, ISP, etc.)
- Comptes Roblox (infos profil, amis, statut)
- Comptes Discord (infos utilisateur, date création, lien profil)
- Whois de domaines

Interface colorée avec animation de titre + menu interactif.

## Fonctionnalités

- [x] Recherche numéro téléphone (via Omkar.cloud)
- [x] Validation email (via MyEmailVerifier – 100/jour gratuit)
- [x] Géolocalisation IP (via ipapi.co – gratuit illimité)
- [x] Infos détaillées Roblox (amis, statut, lien profil)
- [x] Infos Discord (date création, lien profil direct)
- [x] Whois domaine (via api-ninjas.com)
- [x] Animation ASCII titre + couleurs ANSI
- [x] Gestion d’erreurs claire + messages explicatifs

## Prérequis

- Python 3.8+
- Bibliothèques requises :
  ```bash
  pip install requests
  ```

  pour le lancer : 
  ``` bash
  py 119.py 

  ou

  python 119.py
  ```
  