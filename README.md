# Metro Fare Calculator

## Overview

Metro Fare Calculator is a Flask-based web application that helps users calculate metro fares between stations. The application uses metro station data stored in CSV files and provides a simple, user-friendly interface for fare calculation.

## Features

* Calculate metro fares between source and destination stations.
* Supports multiple metro lines.
* Fast fare lookup using CSV-based data.
* Simple and intuitive web interface.
* Built using Python and Flask.

## Technologies Used

* Python
* Flask
* HTML
* CSV Files

## Project Structure

```text
CSICODING/
│
├── app.py
│
├── metro_data/
│   ├── green.csv
│   ├── pink.csv
│   ├── purple.csv
│   ├── yellow.csv
│   └── main.py
│
├── templates/
│   └── index.html
│
├── Metro_Map_2025.pdf
├── Revised_Fare_Chart_for_website.pdf
├── README.md
└── .gitignore
```

## How to Run

1. Clone the repository:

```bash
git clone <repository-url>
```

2. Navigate to the project folder:

```bash
cd CSICODING
```

3. Install Flask:

```bash
pip install flask
```

4. Run the application:

```bash
python app.py
```

5. Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Data Files

The application uses the following metro line datasets:

* Green Line
* Pink Line
* Purple Line
* Yellow Line

All station and fare information is stored in CSV format.

## Future Enhancements

* Route suggestions
* Travel time estimation
* Interactive metro map integration
* Mobile-friendly interface
* Support for additional metro networks

## Author

**Inchara Dhanaraj**

Computer Science Engineering Student
