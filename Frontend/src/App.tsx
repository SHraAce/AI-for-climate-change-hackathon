import { useMemo, useRef, useState } from 'react'
import type { ChangeEvent, DragEvent, ReactNode } from 'react'
import {
  AlertTriangle,
  ArrowUpRight,
  Bell,
  CalendarDays,
  CheckCircle2,
  ChevronDown,
  CloudSun,
  Droplets,
  History,
  Image as ImageIcon,
  LayoutDashboard,
  Leaf,
  Lightbulb,
  MapPin,
  Menu,
  ScanLine,
  Search,
  Sprout,
  Sun,
  ThermometerSun,
  Umbrella,
  UploadCloud,
  Wind,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

type Page = 'Dashboard' | 'Crop Analysis' | 'Weather' | 'Insights' | 'History'

const navItems: { label: Page; icon: typeof LayoutDashboard }[] = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'Crop Analysis', icon: ScanLine },
  { label: 'Weather', icon: CloudSun },
  { label: 'Insights', icon: Lightbulb },
  { label: 'History', icon: History },
]

const forecast = [
  { day: 'Today', temp: 24, rain: 20, icon: 'sun' },
  { day: 'Tue', temp: 23, rain: 35, icon: 'cloud' },
  { day: 'Wed', temp: 21, rain: 70, icon: 'rain' },
  { day: 'Thu', temp: 22, rain: 45, icon: 'cloud' },
  { day: 'Fri', temp: 25, rain: 15, icon: 'sun' },
]

const temperatureData = [
  { time: '6 AM', temp: 18 },
  { time: '9 AM', temp: 21 },
  { time: '12 PM', temp: 24 },
  { time: '3 PM', temp: 26 },
  { time: '6 PM', temp: 22 },
  { time: '9 PM', temp: 20 },
]

const recentAnalyses = [
  { crop: 'Tomato', issue: 'Healthy', date: 'Today, 10:42 AM', confidence: '96%', status: 'healthy', place: 'Pokhara' },
  { crop: 'Rice', issue: 'Early blight suspected', date: 'Yesterday, 4:18 PM', confidence: '78%', status: 'warning', place: 'Chitwan' },
  { crop: 'Potato', issue: 'Healthy', date: '18 Dec, 9:15 AM', confidence: '92%', status: 'healthy', place: 'Kaski' },
]

function App() {
  const [page, setPage] = useState<Page>('Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="brand">
          <span className="brand-mark"><Leaf size={21} strokeWidth={2.4} /></span>
          <span>KrishiVision</span>
        </div>
        <nav className="main-nav" aria-label="Main navigation">
          {navItems.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={page === label ? 'active' : ''}
              onClick={() => { setPage(label); setSidebarOpen(false) }}
            >
              <Icon size={19} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
        <div className="farm-switcher">
          <div className="farm-icon"><Sprout size={18} /></div>
          <div>
            <strong>My farm</strong>
            <span>Kaski, Nepal</span>
          </div>
          <ChevronDown size={16} />
        </div>
      </aside>

      {sidebarOpen && <button className="sidebar-overlay" aria-label="Close menu" onClick={() => setSidebarOpen(false)} />}

      <main className="main-content">
        <header className="topbar">
          <button className="menu-button" aria-label="Open menu" onClick={() => setSidebarOpen(true)}><Menu size={21} /></button>
          <div className="location-pill">
            <MapPin size={16} />
            <span>Pokhara, Nepal</span>
            <ChevronDown size={14} />
          </div>
          <div className="topbar-actions">
            <button className="icon-button" aria-label="Notifications"><Bell size={19} /><span className="notification-dot" /></button>
            <button className="profile-button" aria-label="Open profile"><span>AS</span><ChevronDown size={14} /></button>
          </div>
        </header>

        {page === 'Dashboard' && <DashboardPage goToAnalysis={() => setPage('Crop Analysis')} />}
        {page === 'Crop Analysis' && <AnalysisPage />}
        {page === 'Weather' && <WeatherPage />}
        {page === 'Insights' && <InsightsPage />}
        {page === 'History' && <HistoryPage />}
      </main>
    </div>
  )
}

function PageHeading({ eyebrow, title, action }: { eyebrow: string; title: string; action?: ReactNode }) {
  return (
    <div className="page-heading">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
      </div>
      {action}
    </div>
  )
}

function DashboardPage({ goToAnalysis }: { goToAnalysis: () => void }) {
  return (
    <div className="page">
      <PageHeading
        eyebrow="Sunday, 20 December"
        title="Good morning, Aashish"
        action={<button className="primary-button" onClick={goToAnalysis}><ScanLine size={17} /> Analyse a crop</button>}
      />

      <section className="dashboard-grid">
        <div className="card weather-hero">
          <div className="card-heading">
            <div>
              <span className="card-label">Current weather</span>
              <h2>Pokhara</h2>
            </div>
            <span className="mock-badge">Demo data</span>
          </div>
          <div className="weather-main">
            <div className="weather-sun"><Sun size={44} strokeWidth={1.7} /></div>
            <div><strong>24°</strong><span>Mostly sunny</span></div>
          </div>
          <div className="weather-stats">
            <div><Droplets size={17} /><span><small>Humidity</small><strong>68%</strong></span></div>
            <div><Wind size={17} /><span><small>Wind</small><strong>8 km/h</strong></span></div>
            <div><Umbrella size={17} /><span><small>Rain</small><strong>20%</strong></span></div>
          </div>
        </div>

        <div className="card forecast-card">
          <div className="card-heading">
            <div><span className="card-label">5-day outlook</span><h2>Forecast</h2></div>
            <button className="text-button">View details <ArrowUpRight size={15} /></button>
          </div>
          <div className="forecast-list">
            {forecast.map((item) => (
              <div className="forecast-item" key={item.day}>
                <span>{item.day}</span>
                <div className={`forecast-icon ${item.icon}`}><Sun size={20} /></div>
                <strong>{item.temp}°</strong>
                <small>{item.rain}% rain</small>
              </div>
            ))}
          </div>
        </div>

        <div className="card insights-card">
          <div className="card-heading">
            <div><span className="card-label">For your farm</span><h2>Agricultural insights</h2></div>
          </div>
          <div className="insight-row amber">
            <span className="insight-icon"><AlertTriangle size={18} /></span>
            <div><strong>Moderate leaf disease risk</strong><p>Warm, humid conditions may increase fungal pressure.</p><span>Potential risk · not a diagnosis</span></div>
          </div>
          <div className="insight-row green">
            <span className="insight-icon"><Droplets size={18} /></span>
            <div><strong>Good watering window</strong><p>Morning irrigation is suitable before midday heat.</p><span>Weather observation</span></div>
          </div>
        </div>

        <div className="card recent-card">
          <div className="card-heading">
            <div><span className="card-label">Latest results</span><h2>Recent analyses</h2></div>
            <button className="text-button">View history <ArrowUpRight size={15} /></button>
          </div>
          <div className="analysis-list">
            {recentAnalyses.map((item) => (
              <div className="analysis-row" key={item.crop + item.date}>
                <div className={`crop-thumb ${item.status}`}><Leaf size={20} /></div>
                <div className="analysis-copy">
                  <strong>{item.crop}</strong>
                  <span>{item.issue}</span>
                </div>
                <div className="analysis-meta"><strong>{item.confidence}</strong><span>{item.date}</span></div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}

function AnalysisPage() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState('')
  const [dragging, setDragging] = useState(false)
  const [status, setStatus] = useState<'idle' | 'loading' | 'result' | 'error'>('idle')
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  const selectFile = (selected?: File) => {
    if (!selected) return
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(selected.type)) {
      setError('Please select a JPG, PNG, or WebP image.')
      setStatus('error')
      return
    }
    if (selected.size > 10 * 1024 * 1024) {
      setError('The image is larger than 10 MB.')
      setStatus('error')
      return
    }
    setError('')
    setFile(selected)
    setPreview(URL.createObjectURL(selected))
    setStatus('idle')
  }

  const handleInput = (event: ChangeEvent<HTMLInputElement>) => selectFile(event.target.files?.[0])
  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragging(false)
    selectFile(event.dataTransfer.files?.[0])
  }

  const analyse = () => {
    if (!file) {
      setError('Add a crop image before starting analysis.')
      setStatus('error')
      return
    }
    setStatus('loading')
    window.setTimeout(() => setStatus('result'), 1400)
  }

  return (
    <div className="page analysis-page">
      <PageHeading eyebrow="SEE · UNDERSTAND · ADVISE" title="Crop analysis" />
      <div className="analysis-layout">
        <section className="card upload-card">
          <div className="card-heading">
            <div><span className="card-label">Step 1</span><h2>Add a crop image</h2></div>
            {file && <button className="text-button" onClick={() => { setFile(null); setPreview(''); setStatus('idle') }}>Remove</button>}
          </div>
          <input ref={inputRef} type="file" accept="image/jpeg,image/png,image/webp" onChange={handleInput} hidden />
          {!preview ? (
            <div
              className={`dropzone ${dragging ? 'dragging' : ''}`}
              onDragEnter={() => setDragging(true)}
              onDragLeave={() => setDragging(false)}
              onDragOver={(event) => event.preventDefault()}
              onDrop={handleDrop}
              onClick={() => inputRef.current?.click()}
              role="button"
              tabIndex={0}
            >
              <span className="upload-icon"><UploadCloud size={28} /></span>
              <strong>Drop your crop photo here</strong>
              <span>or click to browse</span>
              <small>JPG, PNG or WebP · Max 10 MB</small>
            </div>
          ) : (
            <div className="image-preview">
              <img src={preview} alt="Uploaded crop preview" />
              <button className="replace-button" onClick={() => inputRef.current?.click()}><ImageIcon size={16} /> Replace image</button>
            </div>
          )}
          {status === 'error' && <div className="form-error"><AlertTriangle size={16} />{error}</div>}
          <button className="primary-button analyse-button" disabled={status === 'loading'} onClick={analyse}>
            {status === 'loading' ? <><span className="spinner" /> Analysing image...</> : <><ScanLine size={17} /> Analyse crop</>}
          </button>
          <p className="mock-notice">Prototype mode: analysis uses clearly labelled demo results until the model API is connected.</p>
        </section>

        <section className="card result-card">
          {status === 'idle' && (
            <div className="empty-result">
              <span><ScanLine size={30} /></span>
              <h2>Ready for analysis</h2>
              <p>Upload a clear photo of a leaf or affected crop area. Results will appear here.</p>
            </div>
          )}
          {status === 'loading' && (
            <div className="empty-result">
              <span className="pulse-icon"><Leaf size={30} /></span>
              <h2>Checking crop health</h2>
              <p>Inspecting visible symptoms and combining image context...</p>
            </div>
          )}
          {status === 'error' && (
            <div className="empty-result">
              <span className="error-icon"><AlertTriangle size={30} /></span>
              <h2>Unable to analyse</h2>
              <p>{error}</p>
            </div>
          )}
          {status === 'result' && <DemoResult />}
        </section>
      </div>
    </div>
  )
}

function DemoResult() {
  return (
    <div className="result-content">
      <div className="result-heading">
        <div>
          <span className="demo-label">Demo result</span>
          <h2>Tomato leaf</h2>
        </div>
        <div className="confidence-ring"><strong>78%</strong><span>confidence</span></div>
      </div>
      <div className="result-status warning">
        <span><AlertTriangle size={18} /></span>
        <div><small>Possible condition</small><strong>Early blight · suspected</strong></div>
      </div>
      <div className="uncertain-note">
        <InfoIcon />
        <p>This is a possible result, not a confirmed diagnosis. Image quality and model limitations can affect accuracy.</p>
      </div>
      <div className="result-section">
        <h3>Visible symptoms</h3>
        <ul>
          <li>Dark spots or lesions on lower leaves</li>
          <li>Possible yellowing around affected areas</li>
        </ul>
      </div>
      <div className="result-section">
        <h3>General next steps</h3>
        <ul>
          <li>Monitor nearby leaves for changes</li>
          <li>Improve spacing and avoid wetting leaves during irrigation</li>
          <li>Consult a local agricultural expert for confirmation</li>
        </ul>
      </div>
      <div className="environment-context">
        <CloudSun size={20} />
        <div><strong>Environmental context</strong><p>High humidity and warm temperatures may increase fungal disease pressure.</p></div>
      </div>
    </div>
  )
}

function InfoIcon() {
  return <span className="info-icon">i</span>
}

function WeatherPage() {
  return (
    <div className="page">
      <PageHeading eyebrow="Environmental intelligence" title="Weather and environment" action={<button className="secondary-button"><CalendarDays size={16} /> Last 7 days</button>} />
      <div className="weather-layout">
        <section className="card weather-detail">
          <div className="card-heading">
            <div><span className="card-label">Current conditions</span><h2>Pokhara, Nepal</h2></div>
            <span className="mock-badge">Demo data</span>
          </div>
          <div className="weather-detail-main">
            <Sun size={64} strokeWidth={1.4} />
            <div><strong>24°C</strong><span>Mostly sunny</span></div>
            <p>Feels like 25°C</p>
          </div>
          <div className="metric-grid">
            <Metric icon={<Droplets />} label="Humidity" value="68%" />
            <Metric icon={<Wind />} label="Wind" value="8 km/h" />
            <Metric icon={<Umbrella />} label="Rainfall" value="20%" />
            <Metric icon={<ThermometerSun />} label="High / Low" value="26° / 18°" />
          </div>
        </section>
        <section className="card chart-card">
          <div className="card-heading"><div><span className="card-label">Today</span><h2>Temperature</h2></div></div>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={temperatureData}>
                <defs>
                  <linearGradient id="temperature" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6f8a52" stopOpacity={0.28} />
                    <stop offset="95%" stopColor="#6f8a52" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#edf0e8" vertical={false} />
                <XAxis dataKey="time" axisLine={false} tickLine={false} tick={{ fill: '#7b8074', fontSize: 12 }} />
                <YAxis domain={[15, 30]} axisLine={false} tickLine={false} tick={{ fill: '#7b8074', fontSize: 12 }} unit="°" />
                <Tooltip />
                <Area type="monotone" dataKey="temp" stroke="#58743d" strokeWidth={2.5} fill="url(#temperature)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="card forecast-wide">
          <div className="card-heading"><div><span className="card-label">Outlook</span><h2>5-day forecast</h2></div></div>
          <div className="forecast-wide-list">
            {forecast.map((item) => (
              <div key={item.day}><span>{item.day}</span><Sun size={24} /><strong>{item.temp}°C</strong><small>{item.rain}% rain</small></div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}

function Metric({ icon, label, value }: { icon: ReactNode; label: string; value: string }) {
  return <div className="metric"><span>{icon}</span><div><small>{label}</small><strong>{value}</strong></div></div>
}

function InsightsPage() {
  return (
    <div className="page">
      <PageHeading eyebrow="Context-aware guidance" title="Agricultural insights" />
      <div className="insights-layout">
        <section className="card priority-card">
          <div className="card-heading"><div><span className="card-label">Priority insight</span><h2>Humidity and leaf health</h2></div><span className="risk-badge">Moderate risk</span></div>
          <p>Warm temperatures combined with 68% humidity may support fungal pressure on susceptible crops.</p>
          <div className="recommendation-list">
            <div><CheckCircle2 size={18} /><span><strong>Observe lower leaves</strong><small>Check for lesions, yellowing, or rapid spread.</small></span></div>
            <div><CheckCircle2 size={18} /><span><strong>Avoid overhead watering late in the day</strong><small>Leaves should have time to dry.</small></span></div>
            <div><CheckCircle2 size={18} /><span><strong>Seek expert confirmation</strong><small>Use local agricultural extension support for treatment decisions.</small></span></div>
          </div>
        </section>
        <aside className="card conditions-card">
          <div className="card-heading"><div><span className="card-label">Confirmed today</span><h2>Conditions</h2></div></div>
          <div className="condition-row"><span><ThermometerSun size={18} /> Temperature</span><strong>24°C</strong></div>
          <div className="condition-row"><span><Droplets size={18} /> Humidity</span><strong>68%</strong></div>
          <div className="condition-row"><span><Umbrella size={18} /> Rain chance</span><strong>20%</strong></div>
        </aside>
      </div>
    </div>
  )
}

function HistoryPage() {
  const [query, setQuery] = useState('')
  const filtered = useMemo(() => recentAnalyses.filter((item) =>
    `${item.crop} ${item.issue}`.toLowerCase().includes(query.toLowerCase())
  ), [query])

  return (
    <div className="page">
      <PageHeading eyebrow="Previous observations" title="Analysis history" action={<button className="primary-button"><ScanLine size={17} /> New analysis</button>} />
      <section className="card history-card">
        <div className="history-toolbar">
          <div className="search-box"><Search size={17} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search crop or condition" /></div>
          <button className="secondary-button"><CalendarDays size={16} /> All dates</button>
        </div>
        <div className="history-table">
          <div className="table-head"><span>Crop</span><span>Result</span><span>Confidence</span><span>Location</span><span>Date</span></div>
          {filtered.map((item) => (
            <div className="table-row" key={item.crop + item.date}>
              <div><span className={`crop-thumb ${item.status}`}><Leaf size={18} /></span><strong>{item.crop}</strong></div>
              <div><span className={`status-pill ${item.status}`}>{item.issue}</span></div>
              <div><strong>{item.confidence}</strong></div>
              <div>{item.place}</div>
              <div>{item.date}</div>
            </div>
          ))}
          {filtered.length === 0 && <div className="no-results">No matching analyses found.</div>}
        </div>
      </section>
    </div>
  )
}

export default App
