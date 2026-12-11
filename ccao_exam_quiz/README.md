# ccao_exam_quiz

Examen blanc interactif CCAO-F : un site statique, sans serveur.

- **`questions.json`** : la banque de questions.
- **`template.html`** et **`template_noir.html`** : les modèles de page, en version classique et néo-noir.
- **`index.html`** et **`index_noir.html`** : les pages générées. On les ouvre directement dans un navigateur.

## Régénérer

1. **À partir du document de questions (docx)**, régénérer `questions.json`. Il faut que `pandoc` soit installé :

```bash
python parse_docx.py <questions.docx> questions.json
```

2. **Reconstruire les deux quiz mélangés** et les injecter dans les pages :

```bash
python build.py
```
