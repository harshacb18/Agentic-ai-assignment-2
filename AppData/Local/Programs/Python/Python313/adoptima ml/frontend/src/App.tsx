import { useMemo, useState } from 'react';

const initialForm = {
  age: 34,
  gender: 'female',
  userIncome: '65000',
  education: 'bachelors',
  occupation: 'marketing',
  adCategory: 'technology',
  adType: 'display',
  productCategory: 'software',
  campaignType: 'awareness',
  adPosition: 'top',
  adDuration: 14,
  deviceType: 'desktop',
  operatingSystem: 'windows',
  browser: 'chrome',
  location: 'north_america',
  timeOfDay: 'afternoon',
  dayOfWeek: 'tuesday',
  timeOnSite: 124,
  pagesVisited: 7,
  previousClicks: 2,
  previousImpressions: 18,
  sessionDuration: 320,
  priorInteractions: 5,
};

const selectOptions = {
  gender: [
    { value: 'female', label: 'Female' },
    { value: 'male', label: 'Male' },
    { value: 'other', label: 'Other' },
  ],
  education: [
    { value: 'high_school', label: 'High School' },
    { value: 'bachelors', label: "Bachelor's" },
    { value: 'masters', label: "Master's" },
    { value: 'phd', label: 'PhD' },
  ],
  occupation: [
    { value: 'marketing', label: 'Marketing' },
    { value: 'sales', label: 'Sales' },
    { value: 'engineering', label: 'Engineering' },
    { value: 'finance', label: 'Finance' },
    { value: 'operations', label: 'Operations' },
  ],
  adCategory: [
    { value: 'technology', label: 'Technology' },
    { value: 'retail', label: 'Retail' },
    { value: 'finance', label: 'Finance' },
    { value: 'gaming', label: 'Gaming' },
    { value: 'health', label: 'Health' },
  ],
  adType: [
    { value: 'display', label: 'Display' },
    { value: 'video', label: 'Video' },
    { value: 'native', label: 'Native' },
    { value: 'social', label: 'Social' },
  ],
  productCategory: [
    { value: 'software', label: 'Software' },
    { value: 'consumer_goods', label: 'Consumer Goods' },
    { value: 'education', label: 'Education' },
    { value: 'automotive', label: 'Automotive' },
  ],
  campaignType: [
    { value: 'awareness', label: 'Awareness' },
    { value: 'conversion', label: 'Conversion' },
    { value: 'retention', label: 'Retention' },
    { value: 'traffic', label: 'Traffic' },
  ],
  adPosition: [
    { value: 'top', label: 'Top' },
    { value: 'side', label: 'Side' },
    { value: 'inline', label: 'Inline' },
    { value: 'footer', label: 'Footer' },
  ],
  deviceType: [
    { value: 'desktop', label: 'Desktop' },
    { value: 'mobile', label: 'Mobile' },
    { value: 'tablet', label: 'Tablet' },
  ],
  operatingSystem: [
    { value: 'windows', label: 'Windows' },
    { value: 'macos', label: 'macOS' },
    { value: 'android', label: 'Android' },
    { value: 'ios', label: 'iOS' },
  ],
  browser: [
    { value: 'chrome', label: 'Chrome' },
    { value: 'safari', label: 'Safari' },
    { value: 'edge', label: 'Edge' },
    { value: 'firefox', label: 'Firefox' },
  ],
  location: [
    { value: 'north_america', label: 'North America' },
    { value: 'europe', label: 'Europe' },
    { value: 'asia', label: 'Asia' },
    { value: 'south_america', label: 'South America' },
  ],
  timeOfDay: [
    { value: 'morning', label: 'Morning' },
    { value: 'afternoon', label: 'Afternoon' },
    { value: 'evening', label: 'Evening' },
    { value: 'night', label: 'Night' },
  ],
  dayOfWeek: [
    { value: 'monday', label: 'Monday' },
    { value: 'tuesday', label: 'Tuesday' },
    { value: 'wednesday', label: 'Wednesday' },
    { value: 'thursday', label: 'Thursday' },
    { value: 'friday', label: 'Friday' },
    { value: 'saturday', label: 'Saturday' },
    { value: 'sunday', label: 'Sunday' },
  ],
};

const analyticsData = {
  predictionsMade: 428,
  averageProbability: 0.68,
  likelyClicks: 289,
  likelyNonClicks: 139,
  distribution: [
    { label: '<20%', value: 8 },
    { label: '20-40%', value: 18 },
    { label: '40-60%', value: 27 },
    { label: '60-80%', value: 30 },
    { label: '80-100%', value: 17 },
  ],
  timeline: [
    { day: 'Mon', value: 42 },
    { day: 'Tue', value: 56 },
    { day: 'Wed', value: 63 },
    { day: 'Thu', value: 71 },
    { day: 'Fri', value: 84 },
    { day: 'Sat', value: 62 },
    { day: 'Sun', value: 50 },
  ],
};

type SelectOption = { value: string; label: string };

type FieldDefinition = {
  label: string;
  name: keyof typeof initialForm;
  type: 'number' | 'select';
  min?: number;
  max?: number;
  unit?: string;
  prefix?: string;
  placeholder?: string;
  options?: SelectOption[];
};

type FieldSection = {
  title: string;
  fields: FieldDefinition[];
};

const fieldDefinitions: FieldSection[] = [
  {
    title: 'User Information',
    fields: [
      { label: 'Age', name: 'age', type: 'number', min: 16, max: 90, unit: 'yrs' },
      { label: 'Gender', name: 'gender', type: 'select', options: selectOptions.gender },
      { label: 'User income', name: 'userIncome', type: 'number', prefix: '$', placeholder: '65000' },
      { label: 'Education level', name: 'education', type: 'select', options: selectOptions.education },
      { label: 'Occupation', name: 'occupation', type: 'select', options: selectOptions.occupation },
    ],
  },
  {
    title: 'Ad Information',
    fields: [
      { label: 'Ad category', name: 'adCategory', type: 'select', options: selectOptions.adCategory },
      { label: 'Ad type', name: 'adType', type: 'select', options: selectOptions.adType },
      { label: 'Product category', name: 'productCategory', type: 'select', options: selectOptions.productCategory },
      { label: 'Campaign type', name: 'campaignType', type: 'select', options: selectOptions.campaignType },
      { label: 'Ad position', name: 'adPosition', type: 'select', options: selectOptions.adPosition },
      { label: 'Ad duration', name: 'adDuration', type: 'number', min: 1, max: 60, unit: 'days' },
    ],
  },
  {
    title: 'Device & Context',
    fields: [
      { label: 'Device type', name: 'deviceType', type: 'select', options: selectOptions.deviceType },
      { label: 'Operating system', name: 'operatingSystem', type: 'select', options: selectOptions.operatingSystem },
      { label: 'Browser', name: 'browser', type: 'select', options: selectOptions.browser },
      { label: 'Location', name: 'location', type: 'select', options: selectOptions.location },
      { label: 'Time of day', name: 'timeOfDay', type: 'select', options: selectOptions.timeOfDay },
      { label: 'Day of week', name: 'dayOfWeek', type: 'select', options: selectOptions.dayOfWeek },
    ],
  },
  {
    title: 'User Behavior',
    fields: [
      { label: 'Time spent on site', name: 'timeOnSite', type: 'number', min: 0, max: 600, unit: 'sec' },
      { label: 'Pages visited', name: 'pagesVisited', type: 'number', min: 0, max: 20 },
      { label: 'Previous clicks', name: 'previousClicks', type: 'number', min: 0, max: 50 },
      { label: 'Previous impressions', name: 'previousImpressions', type: 'number', min: 0, max: 200 },
      { label: 'Session duration', name: 'sessionDuration', type: 'number', min: 0, max: 1200, unit: 'sec' },
      { label: 'Prior interactions', name: 'priorInteractions', type: 'number', min: 0, max: 30 },
    ],
  },
];

const formatPercent = (value: number) => `${Math.round(value * 100)}%`;

const API_URL = import.meta.env.VITE_API_URL ?? '/api';

function App() {
  const [form, setForm] = useState(initialForm);
  const [prediction, setPrediction] = useState<null | {
    probability: number;
    result: 'Likely to Click' | 'Unlikely to Click';
    threshold: number;
    timestamp: string;
  }>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [apiError, setApiError] = useState('');

  const isValid = useMemo(() => {
    const validation: Record<string, string> = {};
    if (form.age < 16 || form.age > 90) validation.age = 'Age must be between 16 and 90.';
    if (form.userIncome === '' || Number(form.userIncome) < 5000) validation.userIncome = 'Enter a valid annual income.';
    if (form.pagesVisited < 0) validation.pagesVisited = 'Value must be positive.';
    if (form.previousClicks < 0) validation.previousClicks = 'Value must be positive.';
    if (form.previousImpressions < 0) validation.previousImpressions = 'Value must be positive.';
    return validation;
  }, [form]);

  const handleChange = (key: keyof typeof initialForm, value: string | number) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const handlePredict = async () => {
    const validation = isValid;
    const requestForm = { ...form };
    setErrors(validation);
    setApiError('');
    setPrediction(null);

    if (Object.keys(validation).length > 0) return;

    setIsLoading(true);
    try {
      const response = await fetch(`${API_URL}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestForm),
      });
      if (!response.ok) throw new Error('The prediction service returned an error.');
      setPrediction(await response.json());
    } catch (error) {
      setApiError(error instanceof Error ? error.message : 'Unable to reach the prediction service.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setForm(initialForm);
    setPrediction(null);
    setErrors({});
    setApiError('');
  };

  const predictionLabel = prediction?.result === 'Likely to Click' ? 'high' : 'neutral';

  return (
    <div className="page-shell">
      <header className="topbar">
        <div className="brand-group">
          <div className="brand-icon">A</div>
          <div>
            <div className="brand-name">Adoptima AI</div>
            <div className="brand-subtitle">AI Ad Intelligence</div>
          </div>
        </div>
        <nav className="main-nav">
          <a href="#prediction">Prediction</a>
          <a href="#analytics">Analytics</a>
          <a href="#model">Model</a>
          <a href="#about">About</a>
        </nav>
        <div className="account-status">
          <span className="status-pill">XGBoost Online</span>
          <button className="profile-button" aria-label="Profile">
            <span>JC</span>
          </button>
        </div>
      </header>

      <section className="hero-section">
        <div className="hero-copy">
          <span className="hero-badge">Powered by XGBoost</span>
          <h1>Predict Ad Engagement Before You Spend.</h1>
          <p>Use machine learning to estimate whether a user is likely to click an advertisement.</p>
          <p className="hero-description">
            Adoptima analyzes user, device, ad, and behavioral signals to help you optimize campaign delivery and budget allocation.
          </p>
        </div>
        <div className="hero-visual">
          <div className="hero-card">
            <div className="hero-card-title">Engagement snapshot</div>
            <div className="hero-card-values">
              <div>
                <span>72%</span>
                <p>Predicted click probability</p>
              </div>
              <div>
                <span>298</span>
                <p>Predictions this week</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <main className="dashboard-grid" id="prediction">
        <section className="form-panel glass-panel">
          <div className="panel-heading">
            <div>
              <h2>Ad & User Information</h2>
              <p>Supply the campaign and behavioral features you want Adoptima to evaluate.</p>
            </div>
            <div className="panel-actions">
              <button className="secondary-button" onClick={handleReset} type="button">Reset</button>
              <button className="primary-button" onClick={handlePredict} type="button" disabled={isLoading}>
                {isLoading ? 'Predicting...' : 'Predict Engagement'}
              </button>
            </div>
          </div>

          {fieldDefinitions.map((section) => (
            <div key={section.title} className="field-section">
              <div className="section-title">{section.title}</div>
              <div className="section-grid">
                {section.fields.map((field) => (
                  <div key={field.name} className="field-item">
                    <label htmlFor={field.name}>{field.label}</label>
                    {field.type === 'select' ? (
                      <select
                        id={field.name}
                        value={form[field.name as keyof typeof form] as string}
                        onChange={(event) => handleChange(field.name, event.target.value)}
                      >
                        {field.options?.map((option) => (
                          <option key={option.value} value={option.value}>{option.label}</option>
                        ))}
                      </select>
                    ) : (
                      <div className="input-with-unit">
                        <input
                          id={field.name}
                          type="number"
                          min={field.min}
                          max={field.max}
                          placeholder={field.placeholder ?? ''}
                          value={form[field.name as keyof typeof form] as number | string}
                          onChange={(event) => handleChange(field.name, Number(event.target.value))}
                        />
                        {field.unit ? <span className="input-unit">{field.unit}</span> : null}
                      </div>
                    )}
                    {errors[field.name] ? <p className="error-text">{errors[field.name]}</p> : null}
                  </div>
                ))}
              </div>
            </div>
          ))}

          <p className="form-note">Prediction is generated by the Adoptima ML model.</p>
          {apiError ? <p className="error-text" role="alert">{apiError}</p> : null}
        </section>

        <aside className="result-panel glass-panel">
          <div className="result-card">
            <div className="result-header">
              <div>
                <p className="result-label">Prediction Result</p>
                <h3>{prediction ? 'Click probability estimate' : 'Ready to predict'}</h3>
              </div>
              <span className={`prediction-badge ${predictionLabel}`}>{prediction ? prediction.result : 'Pending input'}</span>
            </div>

            {prediction ? (
              <div className="result-body">
                <div className="probability-ring" aria-label="Predicted probability">
                  <svg viewBox="0 0 120 120" aria-hidden="true">
                    <circle cx="60" cy="60" r="50" className="ring-bg" />
                    <circle
                      cx="60"
                      cy="60"
                      r="50"
                      className="ring-fill"
                      style={{ strokeDasharray: 314, strokeDashoffset: 314 - prediction.probability * 314 }}
                    />
                  </svg>
                  <div className="ring-value">{formatPercent(prediction.probability)}</div>
                </div>
                <div className="result-metrics">
                  <div className="metric-block">
                    <span>Prediction</span>
                    <strong>{prediction.result}</strong>
                  </div>
                  <div className="metric-block">
                    <span>Model</span>
                    <strong>XGBoost</strong>
                  </div>
                  <div className="metric-block">
                    <span>Threshold</span>
                    <strong>{prediction.threshold}</strong>
                  </div>
                  <div className="metric-block">
                    <span>Timestamp</span>
                    <strong>{prediction.timestamp}</strong>
                  </div>
                </div>
                <div className="result-copy">
                  <p>
                    Based on the provided user and advertisement signals, the model estimates a relatively high likelihood of engagement.
                  </p>
                  <div className="probability-bar">
                    <span style={{ width: `${Math.round(prediction.probability * 100)}%` }} />
                  </div>
                </div>
              </div>
            ) : (
              <div className="result-empty">
                <p>Enter campaign and user information to generate an engagement prediction.</p>
                <div className="empty-illustration" />
              </div>
            )}
          </div>
        </aside>
      </main>

      <section className="analytics-section" id="analytics">
        <div className="section-heading">
          <div>
            <h2>Analytics overview</h2>
            <p>Mock demo metrics show how Adoptima surfaces engagement trends and model outputs.</p>
          </div>
          <span className="badge-outline">Demo analytics</span>
        </div>

        <div className="analytics-cards">
          <div className="stat-card">
            <p>Predictions Made</p>
            <strong>{analyticsData.predictionsMade}</strong>
          </div>
          <div className="stat-card">
            <p>Average Click Probability</p>
            <strong>{formatPercent(analyticsData.averageProbability)}</strong>
          </div>
          <div className="stat-card">
            <p>Likely Clicks</p>
            <strong>{analyticsData.likelyClicks}</strong>
          </div>
          <div className="stat-card">
            <p>Likely Non-Clicks</p>
            <strong>{analyticsData.likelyNonClicks}</strong>
          </div>
        </div>

        <div className="chart-grid">
          <div className="chart-card">
            <div className="chart-title">Click probability distribution</div>
            <div className="chart-bars">
              {analyticsData.distribution.map((bar) => (
                <div key={bar.label} className="chart-bar-item">
                  <span>{bar.label}</span>
                  <div className="chart-bar-track">
                    <div className="chart-bar-fill" style={{ width: `${bar.value}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
          <div className="chart-card">
            <div className="chart-title">Predictions over time</div>
            <div className="line-chart">
              {analyticsData.timeline.map((point, index) => (
                <div key={point.day} className="line-point" style={{ height: `${point.value}%` }}>
                  <span>{point.day}</span>
                  <div />
                </div>
              ))}
            </div>
          </div>
          <div className="chart-card ratio-card">
            <div className="chart-title">Click vs non-click ratio</div>
            <div className="ratio-visual">
              <div className="ratio-segment clicks" style={{ width: `${(analyticsData.likelyClicks / (analyticsData.likelyClicks + analyticsData.likelyNonClicks)) * 100}%` }}>
                Clicks
              </div>
              <div className="ratio-segment non-clicks" style={{ width: `${(analyticsData.likelyNonClicks / (analyticsData.likelyClicks + analyticsData.likelyNonClicks)) * 100}%` }}>
                Non-clicks
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="model-section" id="model">
        <div className="section-heading">
          <div>
            <h2>Model intelligence</h2>
            <p>Adoptima’s prediction pipeline is structured for production-ready performance and explainable outputs.</p>
          </div>
        </div>

        <div className="model-card glass-panel">
          <div className="model-details">
            <div>
              <p>Model</p>
              <strong>XGBoost Classifier</strong>
            </div>
            <div>
              <p>Task</p>
              <strong>Binary Classification</strong>
            </div>
            <div>
              <p>Classes</p>
              <strong>0 — No Click</strong>
            </div>
            <div>
              <p>1 — Click</p>
              <strong>1 — Click</strong>
            </div>
          </div>
          <div className="model-summary">
            <p>
              The model uses signals from user behavior, ad context, and device metadata to estimate the probability of an ad click. This preview is mock-driven for now; API-based predictions can be connected later with minimal integration work.
            </p>
          </div>
        </div>
      </section>

      <section className="about-section" id="about">
        <div className="about-panel glass-panel">
          <h2>About Adoptima AI</h2>
          <p>
            Adoptima AI is designed to help advertising teams make smarter decisions by predicting engagement before the spend occurs. A future FastAPI backend can power the model endpoint, while this React UI remains cleanly decoupled to accept API data with ease.
          </p>
        </div>
      </section>
    </div>
  );
}

export default App;
