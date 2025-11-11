# ML Models

## Overview

Cosmiq uses machine learning to enhance astrological predictions and provide personalized insights. Our ML models are trained on historical astrological data and user feedback to improve accuracy over time.

## Model Architecture

### 1. Prediction Models

We use separate models for different life areas:

- **Career Predictor**: Random Forest Classifier for career-related predictions
- **Relationship Predictor**: Random Forest Classifier for relationship insights
- **Health Predictor**: Random Forest Classifier for health and wellness trends
- **Spiritual Predictor**: Random Forest Classifier for spiritual growth patterns

#### Model Features
Each prediction model uses the following feature categories:

1. **Planetary Positions**: Longitude, latitude, speed, and retrograde status
2. **House Positions**: House cusps and angles (Ascendant, Midheaven)
3. **Aspects**: Aspect types, orbs, and patterns
4. **Elemental Distribution**: Fire, Earth, Air, Water balances
5. **Modal Distribution**: Cardinal, Fixed, Mutable balances
6. **Hemisphere Distribution**: Eastern/Western, Northern/Southern
7. **Patterns**: Stelliums, T-squares, Grand Trines, etc.

#### Training Data
- **Source**: Historical charts with known outcomes
- **Size**: 10,000+ chart samples
- **Features**: 50+ astrological features per chart
- **Labels**: User-reported outcomes and feedback

### 2. Clustering Model

**K-Means Clustering** for chart similarity analysis:

- **Purpose**: Group similar charts for pattern recognition
- **Features**: All planetary and house positions
- **Clusters**: 5-10 groups based on similarity
- **Use Case**: Finding users with similar astrological patterns

### 3. Natural Language Processing

**BERT-based models** for text analysis:

- **Journal Analysis**: Theme extraction and sentiment analysis
- **Chat Understanding**: Intent recognition and context awareness
- **Content Classification**: Categorizing user queries and entries

## Model Training Pipeline

### 1. Data Collection
```python
# Collect chart data with outcomes
charts = collect_charts_with_outcomes()
features = extract_features(charts)
labels = extract_labels(charts)
```

### 2. Feature Engineering
```python
# Extract astrological features
feature_extractor = FeatureExtractor()
features = feature_extractor.extract_features(chart_data)

# Normalize features
scaler = StandardScaler()
normalized_features = scaler.fit_transform(features)
```

### 3. Model Training
```python
# Train Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    random_state=42
)

model.fit(X_train, y_train)
```

### 4. Model Evaluation
```python
# Evaluate model performance
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted')
recall = recall_score(y_test, y_pred, average='weighted')
f1 = f1_score(y_test, y_pred, average='weighted')
```

### 5. Model Deployment
```python
# Save model for production
joblib.dump(model, 'models/career_predictor.pkl')
joblib.dump(scaler, 'models/feature_scaler.pkl')
```

## Model Performance

### Current Metrics

| Model | Accuracy | Precision | Recall | F1-Score |
|-------|----------|-----------|--------|----------|
| Career Predictor | 0.85 | 0.82 | 0.88 | 0.85 |
| Relationship Predictor | 0.82 | 0.80 | 0.85 | 0.82 |
| Health Predictor | 0.78 | 0.75 | 0.82 | 0.78 |
| Spiritual Predictor | 0.80 | 0.78 | 0.83 | 0.80 |

### Feature Importance

Top features for career prediction:
1. Sun-Midheaven aspect
2. Jupiter in 10th house
3. Saturn-Mars aspect
4. Mercury position
5. 6th house planets

## Retraining Strategy

### Automatic Retraining
- **Frequency**: Weekly
- **Trigger**: New data accumulation (>100 new samples)
- **Validation**: A/B testing against current model

### Manual Retraining
- **Trigger**: Performance degradation (>5% drop in accuracy)
- **Process**: Full pipeline re-run with validation
- **Rollback**: Automatic if performance decreases

## Model Explainability

### SHAP Values
We use SHAP (SHapley Additive exPlanations) to explain model predictions:

```python
import shap

# Create explainer
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# Visualize explanations
shap.summary_plot(shap_values, X_test)
```

### Feature Attribution
Each prediction includes:
- **Key influencing factors**: Top 5 features affecting the prediction
- **Confidence breakdown**: Contribution of each feature to confidence
- **Astrological interpretation**: What the features mean in astrological terms

## Ethical Considerations

### Bias Mitigation
- **Data diversity**: Ensure representation across different demographics
- **Fairness testing**: Regular bias audits
- **Transparency**: Clear communication of model limitations

### Privacy Protection
- **Data anonymization**: Remove personal identifiers from training data
- **Federated learning**: Explore privacy-preserving training methods
- **Consent management**: User control over data usage

## Future Enhancements

### Planned Improvements
1. **Deep Learning Models**: Transition to neural networks for complex patterns
2. **Time Series Analysis**: Incorporate temporal patterns in predictions
3. **Multi-modal Learning**: Combine text, chart data, and user behavior
4. **Transfer Learning**: Leverage pre-trained models for better performance

### Research Directions
1. **Astrological Pattern Discovery**: Unsupervised learning for new patterns
2. **Personalized Models**: User-specific model fine-tuning
3. **Real-time Learning**: Online learning for continuous improvement
4. **Cross-cultural Validation**: Test models across different astrological traditions