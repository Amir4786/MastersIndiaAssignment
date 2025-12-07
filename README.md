# MastersIndiaAssignment

**Campaign Management Service CRUD APIs**  

This Django project provides backend APIs for managing discount campaigns. You can create, read, update, and delete campaigns, and fetch available campaigns based on cart parameters. It supports constraints like budget limits, duration, max transactions per customer, and targeting specific customers.

---

## **Setup and Usage**

1. **Create a virtual environment**
python -m venv .venv
2. **Install the requirements**
pip install -r requirements.txt
3. **Run the following command to open the API page**
python manage.py runserver
> The use extension /api/discount_management/
4. To check the **Unit test** cases write
python manage.py test discount_management