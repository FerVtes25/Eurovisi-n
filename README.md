# Eurovision Web App

**Authors:** Fernando Guzmán Muñoz & Fernando Vieites Moreira  
**Course:** Ampliación de Bases de Datos  

## Objective
The goal of this project was to develop a **web application** to **manage, query, and visualize historical data** from the Eurovision Song Contest. The application includes a database with festival data and provides optimized queries using indexes.

## Technologies Used
- **Flask**: Lightweight Python web framework used to build the server-side application. Handles routing, page rendering with **Jinja2 templates**, and database communication.  
- **MongoDB**: NoSQL database storing Eurovision festival information. Each document represents a festival, including **year**, **host country**, and a list of contestants with their results.  
- **HTML & Bootstrap**: Frontend structure and responsive design.

## Application Structure
- **`festivales.json`**: Contains historical festival data imported into MongoDB.  
- **Flask Routes**:
  - View festivals by **year** or **country**.  
  - Query artists with the **highest scores**.  
  - Generate **random Eurovision quizzes**.  
- **Jinja Templates**: Dynamically display data on HTML pages.  
- **MongoDB Aggregations and Filters**: Used for complex queries and rankings.  

## Indexing
To improve query performance, **indexes** were added to the most queried fields: **pais**, **anyo**, **artista**, and **puntuacion**. This allows efficient filtering and sorting of documents.

## Conclusion
This project integrates multiple **web development technologies** with a **NoSQL database**, dynamic templates, and query optimization. It demonstrates **full-stack skills**, including backend development, frontend rendering, and database performance tuning.
