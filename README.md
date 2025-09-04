# PLdb: An interactive Porous Liquid database

PLdb is a locally-hosted database on porous liquids which can be interacted with via a locally-hosted webapp!

## Installation and usage
In terminal, run the following:

conda create -n myenv python=3.13

conda activate myenv

pip install -r requirements.txt

python main.py

nb. this has only been tested on a Windows system in git bash terminal

After running main.py, to view the webapp, visit: http://localhost:8000/

nb. this has only been tested in Chrome on a Windows system

## Data sources
The database has been populated via a semi-automated data extraction workflow from 170 papers on porous liquids published by April 2025. Code used for the data extraction workflow is available at: https://github.com/laura-ellington/lit_data_extraction

## Packages
The web framework is built on FastAPI and uses uvicorn as an ASGI web server.

The database uses SQLModel as an Obejct Relational Mapper (ORM), and alembic for migration management.

`jinja2` is used for HTML templating, pandas for data manipulation, and python-multipart for form processing.

Authentication of web-app users has not yet been implemented but would use PyJWT, bcrypt and passlib.

## Vision
Eventually, the plan is for the database and webapp to be hosted on a virtual server and accessible from other machines, with access level depending upon authentication.

## Acknowledgements
This database was developed by Laura Ellington, Dr Austin Mroz and Prof Kim Jelfs of Imperial College London.
The webapp structure is based on the following template: https://github.com/creepykedi/Fastapi-jewels-tutorial

## License
We release this software under the conditions of the MIT license.


