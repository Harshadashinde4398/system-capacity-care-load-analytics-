# System Capacity & Care Load Analytics

### Unaccompanied Children Care Program

## Project Overview

System Capacity & Care Load Analytics is a data analytics project that examines the workload and operational patterns of the Unaccompanied Children Care Program in the United States.

The project analyzes children in U.S. Customs and Border Protection (CBP) custody and children receiving care through the Department of Health and Human Services (HHS).

The objective is to understand workload trends, analyze operational flows, and support data-driven resource planning through interactive visualizations.

## Problem Statement

Managing the care of unaccompanied children involves monitoring custody levels, transfers, admissions and discharges. Analyzing historical data can help identify workload patterns and provide useful insights for operational monitoring and resource planning.

## Project Objectives

- Analyze CBP custody and HHS care trends.
- Calculate total system workload.
- Examine apprehensions, transfers and discharges.
- Identify daily, monthly and yearly patterns.
- Develop an interactive analytics dashboard.
- Present findings through data visualizations.

## Dataset Description

**Dataset:** HHS Unaccompanied Alien Children Program

**Period:** 12 January 2023 – 21 December 2025

**Records analyzed:** 720

### Main Dataset Variables

- Date
- Children apprehended and placed in CBP custody
- Children in CBP custody
- Children transferred out of CBP custody
- Children in HHS Care
- Children discharged from HHS Care

## Tools and Technologies

| Tool | Purpose |
|---|---|
| Python | Data analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Streamlit | Interactive dashboard |
| GitHub | Project hosting |

## Methodology

1. Dataset collection and understanding.
2. Data cleaning and preprocessing.
3. Exploratory Data Analysis (EDA).
4. Statistical analysis and KPI calculation.
5. Daily, monthly and yearly trend analysis.
6. CBP custody and HHS care comparison.
7. Intake, transfer and discharge analysis.
8. Interactive dashboard development and deployment.

## Key Performance Indicators

| Indicator | Result |
|---|---:|
| Average Total System Load | 6,232.77 |
| Maximum Total System Load | 11,762 |
| Minimum Total System Load | 2,002 |
| Average CBP Custody | 171.49 |
| Average HHS Care | 6,061.28 |

## Dashboard Features

- Interactive date range filter.
- Metric selection.
- Daily, monthly and yearly analysis.
- Key performance indicator cards.
- CBP custody versus HHS care comparison.
- Intake, transfer and discharge analysis.
- Net Intake Pressure analysis.
- Filtered dataset display.
- CSV download functionality.

## Live Dashboard

[Open System Capacity & Care Load Analytics](https://en9n5d97zdmhjk97isczel.streamlit.app/)

## Project Repository

[View GitHub Repository](https://github.com/Harshadashinde4398/system-capacity-care-load-analytics-)

## Project Documentation

The Executive Summary is available in this repository:

`Executive_Summary_System_Capacity_Care_Load_Analytics.pdf`

## Recommendations

- Monitor changes in CBP custody and HHS care levels.
- Use historical trends for resource planning.
- Track transfers and discharges.
- Maintain accurate and complete records.
- Use interactive dashboards for operational monitoring.

## Limitations

The dataset does not contain verified system capacity thresholds. Therefore, this analysis measures recorded workload and historical trends rather than directly determining whether actual capacity limits were exceeded.

## Conclusion

This project demonstrates how Python-based data analytics and interactive visualization can transform raw operational data into meaningful insights. The dashboard provides an accessible way to explore historical workload trends, compare custody and care levels, and understand operational flows.

---

**Project Category:** Data Analytics and Visualization  
**Primary Technology:** Python and Streamlit  
**Dataset:** HHS Unaccompanied Alien Children Program
