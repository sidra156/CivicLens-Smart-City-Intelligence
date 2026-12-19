# CivicLens Advanced Streamlit

Advanced single-folder Streamlit smart-city civic reporting prototype featuring:
- Citizen registration/login and admin account
- Interactive OpenStreetMap, light/dark tile layers, issue pins, tooltips and popups
- Report creation with coordinates and photo evidence
- Issue category, severity and priority scoring demo
- Citizen report history and status tracking
- Admin report management and priority updates
- Analytics charts and CSV export
- SQLite database created automatically

## Run on Windows (VS Code)
```powershell
cd CivicLens_Advanced_Streamlit
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Then open the local Streamlit URL shown in the terminal.

## Demo admin
- Email: `admin@civiclens.local`
- Password: `admin123`

## Notes
- Maps use online OpenStreetMap/Carto tile services; internet is needed for map tiles.
- Initial sample incidents are around Hyderabad and are demo records.
- The severity/priority layer is rule-based demonstration logic, not a trained ML model.
- This is a project prototype; change the demo admin password before any public deployment.
- The app, database, and uploads are kept within this single project folder.
