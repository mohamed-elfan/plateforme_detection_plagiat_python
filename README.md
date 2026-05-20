# Plateforme de detection de plagiat pour travaux universitaires

Projet Python/Flask simple pour deposer des travaux et comparer leur similarite.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Ouvrir: http://127.0.0.1:5000

## Fonctionnalites
- Ajouter un travail universitaire (.txt, .pdf, .docx)
- Voir la liste des travaux
- Comparer un nouveau document avec les travaux deja enregistres
- Score de similarite en pourcentage
- Rapport simple avec phrases similaires

## Structure
- `run.py`: lancement de l'application
- `app/routes.py`: pages web
- `app/plagiarism.py`: logique de detection
- `submissions/`: travaux enregistres
- `uploads/`: fichiers temporaires
