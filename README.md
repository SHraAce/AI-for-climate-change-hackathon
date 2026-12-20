# GreenBox
### AI-Powered Crop Health Monitoring and Agricultural Intelligence Platform

**Smart Agriculture. Smarter Decisions. Healthier Crops.**

## Overview

GreenBox is an AI-powered agricultural platform designed to help farmers identify crop diseases, monitor environmental conditions, and make informed farming decisions.

By combining computer vision, machine learning, and real-time weather information, GreenBox aims to provide farmers with a centralised platform for understanding crop health and potential agricultural risks.

Our goal is to make agricultural intelligence more accessible, particularly to small-scale farmers in Nepal.

## The Problem

Farmers face several challenges that affect agricultural productivity:

- **Crop Diseases:** Identifying diseases early can be difficult, leading to delayed treatment and potential crop losses.
- **Limited Expertise:** Access to agricultural specialists is not always readily available.
- **Unpredictable Weather:** Changes in temperature, humidity, and rainfall can significantly affect crop health.
- **Fragmented Information:** Agricultural and environmental information is often scattered across different platforms.

## Our Solution

GreenBox brings these capabilities together into one platform.

Farmers can upload images of their crops, allowing an AI model to identify potential diseases. The platform also retrieves environmental information based on their location and combines the available data to provide relevant agricultural recommendations.

The system follows three core principles:

1. **Detect:** Identify potential crop diseases using computer vision.
2. **Analyse:** Understand environmental conditions using weather data.
3. **Recommend:** Provide contextual agricultural guidance based on the collected information.

## Core Features

### 1. AI-Based Disease Detection
- Analyse crop images using deep learning.
- Identify supported crop diseases.
- Distinguish between healthy and potentially diseased plants.
- Display prediction confidence and disease information.

### 2. Weather Monitoring
- Location-based weather information.
- Temperature and humidity monitoring.
- Rainfall and weather forecasts.
- Environmental information relevant to agricultural planning.

### 3. Agricultural Recommendations
- Disease-specific management guidance.
- Preventive agricultural measures.
- Environmental risk considerations.
- Contextual recommendations combining disease predictions and weather information.

### 4. Farmer Dashboard
- Simple and accessible interface.
- Crop image uploads.
- Disease detection results.
- Weather information.
- Previous analysis records.

## Technical Architecture

GreenBox uses a modular architecture in which each component handles a specific responsibility.

```text
              FARMER
                 |
                 v
          FRONTEND (React)
                 |
                 v
          BACKEND (FastAPI)
                 |
       +---------+---------+
       |         |         |
       v         v         v
    AI MODEL   WEATHER   DATABASE
       |         API
       |         |
       +----+----+
            |
            v
    RECOMMENDATION ENGINE
            |
            v
      RESULTS DASHBOARD
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and AI development |
| React | Frontend |
| TypeScript | Frontend programming |
| Tailwind CSS | Interface styling |
| FastAPI | Backend API |
| TensorFlow / Keras | Deep learning |
| OpenCV | Image processing |
| MobileNetV2 | Proposed AI architecture |
| SQLite | Database |
| Open-Meteo API | Weather information |
| Git & GitHub | Version control |

## AI and Computer Vision

GreenBox will initially use Convolutional Neural Networks (CNNs) for crop disease classification.

MobileNetV2 is a potential model architecture due to its computational efficiency and suitability for image classification.

The initial model will be trained using publicly available agricultural datasets, such as PlantVillage.

Initial crop coverage may include:

- Tomato
- Potato
- Rice
- Maize

The model will require testing with real-world agricultural images to evaluate its reliability outside controlled environments.

## Recommendation Engine

One of GreenBox's key components is its recommendation engine.

Rather than displaying disease predictions and weather information separately, the system aims to combine them to provide more meaningful# GreenBox
### AI-Powered Crop Health Monitoring and Agricultural Intelligence Platform

**Smart Agriculture. Smarter Decisions. Healthier Crops.**

## Overview

GreenBox is an AI-powered agricultural platform designed to help farmers identify crop diseases, monitor environmental conditions, and make informed farming decisions.

By combining computer vision, machine learning, and real-time weather information, GreenBox aims to provide farmers with a centralised platform for understanding crop health and potential agricultural risks.

Our goal is to make agricultural intelligence more accessible, particularly to small-scale farmers in Nepal.

## The Problem

Farmers face several challenges that affect agricultural productivity:

- **Crop Diseases:** Identifying diseases early can be difficult, leading to delayed treatment and potential crop losses.
- **Limited Expertise:** Access to agricultural specialists is not always readily available.
- **Unpredictable Weather:** Changes in temperature, humidity, and rainfall can significantly affect crop health.
- **Fragmented Information:** Agricultural and environmental information is often scattered across different platforms.

## Our Solution

GreenBox brings these capabilities together into one platform.

Farmers can upload images of their crops, allowing an AI model to identify potential diseases. The platform also retrieves environmental information based on their location and combines the available data to provide relevant agricultural recommendations.

The system follows three core principles:

1. **Detect:** Identify potential crop diseases using computer vision.
2. **Analyse:** Understand environmental conditions using weather data.
3. **Recommend:** Provide contextual agricultural guidance based on the collected information.

## Core Features

### 1. AI-Based Disease Detection
- Analyse crop images using deep learning.
- Identify supported crop diseases.
- Distinguish between healthy and potentially diseased plants.
- Display prediction confidence and disease information.

### 2. Weather Monitoring
- Location-based weather information.
- Temperature and humidity monitoring.
- Rainfall and weather forecasts.
- Environmental information relevant to agricultural planning.

### 3. Agricultural Recommendations
- Disease-specific management guidance.
- Preventive agricultural measures.
- Environmental risk considerations.
- Contextual recommendations combining disease predictions and weather information.

### 4. Farmer Dashboard
- Simple and accessible interface.
- Crop image uploads.
- Disease detection results.
- Weather information.
- Previous analysis records.

## Technical Architecture

GreenBox uses a modular architecture in which each component handles a specific responsibility.

```text
              FARMER
                 |
                 v
          FRONTEND (React)
                 |
                 v
          BACKEND (FastAPI)
                 |
       +---------+---------+
       |         |         |
       v         v         v
    AI MODEL   WEATHER   DATABASE
       |         API
       |         |
       +----+----+
            |
            v
    RECOMMENDATION ENGINE
            |
            v
      RESULTS DASHBOARD
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and AI development |
| React | Frontend |
| TypeScript | Frontend programming |
| Tailwind CSS | Interface styling |
| FastAPI | Backend API |
| TensorFlow / Keras | Deep learning |
| OpenCV | Image processing |
| MobileNetV2 | Proposed AI architecture |
| SQLite | Database |
| Open-Meteo API | Weather information |
| Git & GitHub | Version control |

## AI and Computer Vision

GreenBox will initially use Convolutional Neural Networks (CNNs) for crop disease classification.

MobileNetV2 is a potential model architecture due to its computational efficiency and suitability for image classification.

The initial model will be trained using publicly available agricultural datasets, such as PlantVillage.

Initial crop coverage may include:

- Tomato
- Potato
- Rice
- Maize

The model will require testing with real-world agricultural images to evaluate its reliability outside controlled environments.

## Recommendation Engine

One of GreenBox's key components is its recommendation engine.

Rather than displaying disease predictions and weather information separately, the system aims to combine them to provide more meaningful# GreenBox
### AI-Powered Crop Health Monitoring and Agricultural Intelligence Platform

**Smart Agriculture. Smarter Decisions. Healthier Crops.**

## Overview

GreenBox is an AI-powered agricultural platform designed to help farmers identify crop diseases, monitor environmental conditions, and make informed farming decisions.

By combining computer vision, machine learning, and real-time weather information, GreenBox aims to provide farmers with a centralised platform for understanding crop health and potential agricultural risks.

Our goal is to make agricultural intelligence more accessible, particularly to small-scale farmers in Nepal.

## The Problem

Farmers face several challenges that affect agricultural productivity:

- **Crop Diseases:** Identifying diseases early can be difficult, leading to delayed treatment and potential crop losses.
- **Limited Expertise:** Access to agricultural specialists is not always readily available.
- **Unpredictable Weather:** Changes in temperature, humidity, and rainfall can significantly affect crop health.
- **Fragmented Information:** Agricultural and environmental information is often scattered across different platforms.

## Our Solution

GreenBox brings these capabilities together into one platform.

Farmers can upload images of their crops, allowing an AI model to identify potential diseases. The platform also retrieves environmental information based on their location and combines the available data to provide relevant agricultural recommendations.

The system follows three core principles:

1. **Detect:** Identify potential crop diseases using computer vision.
2. **Analyse:** Understand environmental conditions using weather data.
3. **Recommend:** Provide contextual agricultural guidance based on the collected information.

## Core Features

### 1. AI-Based Disease Detection
- Analyse crop images using deep learning.
- Identify supported crop diseases.
- Distinguish between healthy and potentially diseased plants.
- Display prediction confidence and disease information.

### 2. Weather Monitoring
- Location-based weather information.
- Temperature and humidity monitoring.
- Rainfall and weather forecasts.
- Environmental information relevant to agricultural planning.

### 3. Agricultural Recommendations
- Disease-specific management guidance.
- Preventive agricultural measures.
- Environmental risk considerations.
- Contextual recommendations combining disease predictions and weather information.

### 4. Farmer Dashboard
- Simple and accessible interface.
- Crop image uploads.
- Disease detection results.
- Weather information.
- Previous analysis records.

## Technical Architecture

GreenBox uses a modular architecture in which each component handles a specific responsibility.

```text
              FARMER
                 |
                 v
          FRONTEND (React)
                 |
                 v
          BACKEND (FastAPI)
                 |
       +---------+---------+
       |         |         |
       v         v         v
    AI MODEL   WEATHER   DATABASE
       |         API
       |         |
       +----+----+
            |
            v
    RECOMMENDATION ENGINE
            |
            v
      RESULTS DASHBOARD
```

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and AI development |
| React | Frontend |
| TypeScript | Frontend programming |
| Tailwind CSS | Interface styling |
| FastAPI | Backend API |
| TensorFlow / Keras | Deep learning |
| OpenCV | Image processing |
| MobileNetV2 | Proposed AI architecture |
| SQLite | Database |
| Open-Meteo API | Weather information |
| Git & GitHub | Version control |

## AI and Computer Vision

GreenBox will initially use Convolutional Neural Networks (CNNs) for crop disease classification.

MobileNetV2 is a potential model architecture due to its computational efficiency and suitability for image classification.

The initial model will be trained using publicly available agricultural datasets, such as PlantVillage.

Initial crop coverage may include:

- Tomato
- Potato
- Rice
- Maize

The model will require testing with real-world agricultural images to evaluate its reliability outside controlled environments.

## Recommendation Engine

One of GreenBox's key components is its recommendation engine.

Rather than displaying disease predictions and weather information separately, the system aims to combine them to provide more meaningful
