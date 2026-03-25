import { useState, useEffect, useCallback } from 'react'
import './index.css'

const API_BASE = 'http://localhost:8000'

// ─── Agent Config ───
const AGENTS = [
  { key: 'ceo', name: 'CEO Agent', icon: '👔', role: 'Strategic Planning', color: '#a855f7' },
  { key: 'marketing', name: 'Marketing Agent', icon: '📢', role: 'Campaigns & Content', color: '#06b6d4' },
  { key: 'sales', name: 'Sales Agent', icon: '🤝', role: 'Leads & Conversion', color: '#22c55e' },
  { key: 'operations', name: 'Operations Agent', icon: '⚙️', role: 'Workflows & Process', color: '#f59e0b' },
  { key: 'finance', name: 'Finance Agent', icon: '💰', role: 'Budget & Analytics', color: '#3b82f6' },
]

const TEMPLATES = [
  { id: 'ecommerce', name: 'E-Commerce', emoji: '🛒', desc: 'Online store with products' },
  { id: 'saas', name: 'SaaS', emoji: '☁️', desc: 'Software subscription' },
  { id: 'agency', name: 'Agency', emoji: '🏢', desc: 'Service-based business' },
  { id: 'consulting', name: 'Consulting', emoji: '💼', desc: 'Expert advisory' },
  { id: 'content_creator', name: 'Content', emoji: '🎬', desc: 'Digital content brand' },
  { id: 'general', name: 'Custom', emoji: '✨', desc: 'Build from scratch' },
]

// ─── Landing Page ───
function LandingPage({ onGetStarted, onFounderMode }) {
  return (
    <div className="landing-hero">
      <div className="hero-badge">🤖 AI-Powered Business Automation</div>
      <h1 className="hero-title">
        Run Your Entire Company<br />with <span>AI Agents</span>
      </h1>
      <p className="hero-desc">
        Enter your product, audience, and budget. Our 5 AI agents — CEO, Marketing, Sales, Operations, and Finance — will build and run your business autonomously.
      </p>
      <div className="hero-actions">
        <button className="btn btn-launch" onClick={onGetStarted}>
          🚀 Launch Your AI Company
        </button>
        <button className="btn btn-secondary" onClick={onFounderMode}>
          ⚡ AI Founder Mode
        </button>
      </div>

      <div className="features-grid mt-8">
        {[
          { icon: '⚡', title: 'AI Founder Mode', desc: 'Type one sentence → get a complete company with name, strategy, marketing plan, and financial projections.' },
          { icon: '🧪', title: 'Simulation Mode', desc: 'Test your business idea risk-free. Simulate 30/60/90 days of outcomes before spending a dollar.' },
          { icon: '🔍', title: 'Decision Transparency', desc: 'Every AI decision shows WHY it was made, confidence level, data used, and risk assessment.' },
          { icon: '🧠', title: '5 AI Agents', desc: 'CEO, Marketing, Sales, Operations, Finance — each with specialized intelligence working together.' },
          { icon: '📊', title: 'Live Command Center', desc: 'Watch agents communicate and make decisions in real-time with animated activity feeds.' },
          { icon: '🔄', title: 'Self-Optimizing', desc: 'Agents detect underperformance, trigger strategy pivots, and improve autonomously.' },
        ].map((f, i) => (
          <div key={i} className="glass-card feature-card">
            <div className="feature-icon">{f.icon}</div>
            <div className="feature-title">{f.title}</div>
            <div className="feature-desc">{f.desc}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

// ─── Company Setup Wizard ───
function CompanyWizard({ onLaunch }) {
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({
    template: 'general',
    company_name: '',
    product: '',
    audience: '',
    budget: '5000',
  })

  const steps = ['Template', 'Details', 'Audience', 'Launch']
  const update = (key, val) => setForm(prev => ({ ...prev, [key]: val }))

  const canProceed = () => {
    if (step === 0) return form.template
    if (step === 1) return form.company_name && form.product
    if (step === 2) return form.audience && form.budget
    return true
  }

  return (
    <div style={{ maxWidth: 700, margin: '0 auto' }}>
      {/* Steps indicator */}
      <div className="wizard-steps">
        {steps.map((s, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div className={`wizard-step ${i === step ? 'active' : i < step ? 'completed' : ''}`}>
              <span className="wizard-step-number">{i < step ? '✓' : i + 1}</span>
              {s}
            </div>
            {i < steps.length - 1 && <div className="wizard-connector" />}
          </div>
        ))}
      </div>

      <div className="glass-card">
        {/* Step 0: Template */}
        {step === 0 && (
          <>
            <h2 style={{ marginBottom: 8 }}>Choose Your Business Type</h2>
            <p style={{ color: 'var(--text-secondary)', marginBottom: 24, fontSize: '0.9rem' }}>
              Select a template to pre-configure your AI agents
            </p>
            <div className="template-grid">
              {TEMPLATES.map(t => (
                <div
                  key={t.id}
                  className={`glass-card template-card ${form.template === t.id ? 'selected' : ''}`}
                  onClick={() => update('template', t.id)}
                >
                  <div className="template-emoji">{t.emoji}</div>
                  <div className="template-name">{t.name}</div>
                  <div className="template-desc">{t.desc}</div>
                </div>
              ))}
            </div>
          </>
        )}

        {/* Step 1: Company Details */}
        {step === 1 && (
          <>
            <h2 style={{ marginBottom: 24 }}>Company Details</h2>
            <div className="form-group">
              <label className="form-label">Company Name</label>
              <input
                className="form-input"
                placeholder="e.g., EcoBottle Co."
                value={form.company_name}
                onChange={e => update('company_name', e.target.value)}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Product / Service Description</label>
              <textarea
                className="form-textarea"
                placeholder="Describe what your company sells or offers..."
                value={form.product}
                onChange={e => update('product', e.target.value)}
              />
            </div>
          </>
        )}

        {/* Step 2: Audience & Budget */}
        {step === 2 && (
          <>
            <h2 style={{ marginBottom: 24 }}>Target Audience & Budget</h2>
            <div className="form-group">
              <label className="form-label">Target Audience</label>
              <textarea
                className="form-textarea"
                placeholder="Who are your ideal customers? Age, interests, pain points..."
                value={form.audience}
                onChange={e => update('audience', e.target.value)}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Monthly Budget (USD)</label>
              <input
                className="form-input"
                type="number"
                placeholder="5000"
                value={form.budget}
                onChange={e => update('budget', e.target.value)}
              />
            </div>
          </>
        )}

        {/* Step 3: Review & Launch */}
        {step === 3 && (
          <>
            <h2 style={{ marginBottom: 24 }}>🚀 Ready to Launch</h2>
            <div style={{ display: 'grid', gap: 12 }}>
              {[
                ['Template', TEMPLATES.find(t => t.id === form.template)?.name],
                ['Company', form.company_name],
                ['Product', form.product],
                ['Audience', form.audience],
                ['Budget', `$${form.budget}/month`],
              ].map(([label, value]) => (
                <div key={label} style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 0', borderBottom: '1px solid var(--border-glass)' }}>
                  <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>{label}</span>
                  <span style={{ fontWeight: 600, textAlign: 'right', maxWidth: '60%' }}>{value}</span>
                </div>
              ))}
            </div>
            <div className="text-center mt-8">
              <button className="btn btn-launch" onClick={() => onLaunch(form)}>
                ⚡ Activate AI Agents
              </button>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: 12 }}>
                5 AI agents will start working on your business immediately
              </p>
            </div>
          </>
        )}

        {/* Navigation */}
        {step < 3 && (
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 24 }}>
            <button
              className="btn btn-ghost"
              onClick={() => setStep(s => s - 1)}
              disabled={step === 0}
            >
              ← Back
            </button>
            <button
              className="btn btn-primary"
              onClick={() => setStep(s => s + 1)}
              disabled={!canProceed()}
            >
              Next →
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

// ─── Command Center (Live Dashboard) ───
function CommandCenter({ companyId, launchResult }) {
  const [dashboard, setDashboard] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')
  const [simResult, setSimResult] = useState(null)
  const [simLoading, setSimLoading] = useState(false)

  useEffect(() => {
    if (!companyId) return
    const fetchDashboard = async () => {
      try {
        const res = await fetch(`${API_BASE}/api/company/${companyId}/dashboard`)
        if (res.ok) setDashboard(await res.json())
      } catch (e) { /* retry later */ }
    }
    fetchDashboard()
    const interval = setInterval(fetchDashboard, 5000)
    return () => clearInterval(interval)
  }, [companyId])

  const data = dashboard || launchResult || {}
  const agents = data.agents || {}
  const results = data.results || launchResult?.results || {}
  const messages = data.recent_messages || []
  const msgStats = data.message_stats || launchResult?.message_stats || {}

  // Extract strategies from results
  const ceoStrat = results.ceo_strategy?.strategy || {}
  const mktStrat = results.marketing?.strategy || {}
  const salesStrat = results.sales?.strategy || {}
  const opsStrat = results.operations?.plan || {}
  const finStrat = results.finance?.plan || {}

  return (
    <div>
      {/* Company Status Bar */}
      <div className="glass-card mb-4" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <h2 style={{ fontSize: '1.3rem', fontWeight: 700 }}>
            {data.company_name || 'AI Company'} 
            <span style={{ fontSize: '0.8rem', color: 'var(--accent-green)', marginLeft: 12, fontWeight: 500 }}>
              ● {data.state || 'running'}
            </span>
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Company ID: {companyId}</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <div className="glass-card metric-card" style={{ padding: '12px 20px' }}>
            <div className="metric-value" style={{ fontSize: '1.5rem' }}>{msgStats.total_messages || 0}</div>
            <div className="metric-label">Messages</div>
          </div>
          <div className="glass-card metric-card" style={{ padding: '12px 20px' }}>
            <div className="metric-value" style={{ fontSize: '1.5rem' }}>5</div>
            <div className="metric-label">Agents</div>
          </div>
        </div>
      </div>

      {/* Agent Cards */}
      <div className="grid-5 mb-4">
        {AGENTS.map(agent => {
          const agentKey = agent.key.charAt(0).toUpperCase() + agent.key.slice(1) + 'Agent'
          const status = agents[agentKey] || {}
          return (
            <div key={agent.key} className="glass-card agent-card" data-agent={agent.key}>
              <div className={`agent-icon ${agent.key}`}>{agent.icon}</div>
              <div className="agent-name">{agent.name}</div>
              <div className="agent-role">{agent.role}</div>
              <div className={`agent-state ${status.state || 'idle'}`}>
                {status.state || 'idle'}
              </div>
              <div style={{ marginTop: 8, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                {status.total_activities || 0} activities
              </div>
            </div>
          )
        })}
      </div>

      {/* Tabs */}
      <div className="tabs">
        {['overview', 'marketing', 'sales', 'operations', 'finance', 'simulate', 'activity'].map(tab => (
          <button
            key={tab}
            className={`tab ${activeTab === tab ? 'active' : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab === 'simulate' ? '🧪 Simulate' : tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid-2">
          <div className="glass-card">
            <h3 style={{ marginBottom: 16 }}>🎯 Company Vision</h3>
            <p style={{ color: 'var(--text-secondary)', lineHeight: 1.6 }}>
              {ceoStrat.company_vision || 'Vision will appear after agent processing...'}
            </p>
            <div className="mt-4">
              <strong style={{ color: 'var(--accent-cyan)' }}>Value Proposition:</strong>
              <p style={{ color: 'var(--text-secondary)', marginTop: 4 }}>
                {ceoStrat.value_proposition || 'Pending...'}
              </p>
            </div>
            {ceoStrat.revenue_model && (
              <div className="mt-4">
                <strong style={{ color: 'var(--accent-green)' }}>Revenue Model:</strong>
                <p style={{ color: 'var(--text-secondary)', marginTop: 4 }}>{ceoStrat.revenue_model}</p>
              </div>
            )}
          </div>
          <div className="glass-card">
            <h3 style={{ marginBottom: 16 }}>📈 Key Metrics Targets</h3>
            <div style={{ display: 'grid', gap: 8 }}>
              {(ceoStrat['30_day_goals'] || ['Awaiting strategy...']).map((g, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 12px', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                  <span style={{ color: 'var(--accent-purple)' }}>🎯</span>
                  <span style={{ fontSize: '0.9rem' }}>{g}</span>
                </div>
              ))}
            </div>
            {ceoStrat.estimated_monthly_revenue && (
              <div className="mt-4" style={{ padding: '12px', background: 'rgba(34, 197, 94, 0.1)', borderRadius: 'var(--radius-sm)' }}>
                <div style={{ color: 'var(--accent-green)', fontWeight: 700, fontSize: '1.3rem' }}>
                  ${Number(ceoStrat.estimated_monthly_revenue).toLocaleString()}/mo
                </div>
                <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Estimated Revenue</div>
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'marketing' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 16 }}>📢 Marketing Strategy</h3>
          {mktStrat.brand_positioning && (
            <div className="mb-4">
              <strong>Brand Positioning:</strong>
              <p style={{ color: 'var(--text-secondary)', marginTop: 4 }}>{mktStrat.brand_positioning}</p>
            </div>
          )}
          {mktStrat.campaigns && (
            <div>
              <strong>Campaigns ({mktStrat.campaigns.length}):</strong>
              <div className="mt-4" style={{ display: 'grid', gap: 12 }}>
                {mktStrat.campaigns.map((c, i) => (
                  <div key={i} style={{ padding: 16, background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)', borderLeft: '3px solid var(--color-marketing)' }}>
                    <div style={{ fontWeight: 600 }}>{c.name || `Campaign ${i+1}`}</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: 4 }}>{c.objective}</div>
                    {c.ad_copy && <div style={{ marginTop: 8, padding: '8px 12px', background: 'var(--bg-tertiary)', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem', fontStyle: 'italic' }}>"{c.ad_copy}"</div>}
                    <div style={{ display: 'flex', gap: 16, marginTop: 8, fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                      {c.channel && <span>📍 {c.channel}</span>}
                      {c.budget && <span>💵 ${c.budget}</span>}
                      {c.expected_leads && <span>🎯 {c.expected_leads} leads</span>}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
          {!mktStrat.campaigns && <div style={{ color: 'var(--text-muted)' }}>Marketing strategy will appear after agents complete processing...</div>}
        </div>
      )}

      {activeTab === 'sales' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 16 }}>🤝 Sales Strategy</h3>
          {salesStrat.sales_approach && (
            <div className="mb-4">
              <strong>Approach:</strong> <span style={{ color: 'var(--accent-green)' }}>{salesStrat.sales_approach}</span>
            </div>
          )}
          {salesStrat.pricing_strategy && (
            <div className="mb-4">
              <strong>Pricing Model:</strong> <span>{salesStrat.pricing_strategy.model}</span>
              {salesStrat.pricing_strategy.tiers && (
                <div className="grid-3 mt-4">
                  {salesStrat.pricing_strategy.tiers.map((t, i) => (
                    <div key={i} className="glass-card text-center" style={{ padding: 16 }}>
                      <div style={{ fontWeight: 600 }}>{t.name}</div>
                      <div style={{ color: 'var(--accent-green)', fontSize: '1.3rem', fontWeight: 700, margin: '8px 0' }}>${t.price}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{(t.features || []).join(', ')}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
          {salesStrat['30_day_targets'] && (
            <div>
              <strong>30-Day Targets:</strong>
              <div className="grid-3 mt-4">
                {Object.entries(salesStrat['30_day_targets']).map(([k, v]) => (
                  <div key={k} className="glass-card metric-card" style={{ padding: 12 }}>
                    <div className="metric-value" style={{ fontSize: '1.3rem' }}>{typeof v === 'number' ? v.toLocaleString() : v}</div>
                    <div className="metric-label">{k.replace(/_/g, ' ')}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          {!salesStrat.sales_approach && <div style={{ color: 'var(--text-muted)' }}>Sales strategy will appear after agents complete processing...</div>}
        </div>
      )}

      {activeTab === 'operations' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 16 }}>⚙️ Operations Plan</h3>
          {opsStrat.operational_framework && (
            <div className="mb-4">
              <p style={{ color: 'var(--text-secondary)' }}>{opsStrat.operational_framework}</p>
            </div>
          )}
          {opsStrat.workflows && (
            <div>
              <strong>Workflows ({opsStrat.workflows.length}):</strong>
              <div className="mt-4" style={{ display: 'grid', gap: 8 }}>
                {opsStrat.workflows.map((w, i) => (
                  <div key={i} style={{ padding: 12, background: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--color-operations)' }}>
                    <div style={{ fontWeight: 600 }}>{w.name}</div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{w.description}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 4 }}>Frequency: {w.frequency} | Priority: {w.priority}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          {opsStrat.risk_register && (
            <div className="mt-4">
              <strong>Risk Register ({opsStrat.risk_register.length} risks):</strong>
              <div className="mt-4" style={{ display: 'grid', gap: 4 }}>
                {opsStrat.risk_register.map((r, i) => (
                  <div key={i} style={{ padding: 8, fontSize: '0.85rem', display: 'flex', justifyContent: 'space-between' }}>
                    <span>{r.risk}</span>
                    <span style={{ color: r.probability === 'high' ? 'var(--accent-red)' : 'var(--accent-amber)', fontSize: '0.75rem' }}>
                      {r.probability} / {r.impact}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
          {!opsStrat.operational_framework && <div style={{ color: 'var(--text-muted)' }}>Operations plan will appear after agents complete processing...</div>}
        </div>
      )}

      {activeTab === 'finance' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 16 }}>💰 Financial Plan</h3>
          {finStrat.budget_allocation && (
            <div className="mb-4">
              <strong>Budget Allocation:</strong>
              <div className="grid-3 mt-4">
                {Object.entries(finStrat.budget_allocation).map(([dept, info]) => (
                  <div key={dept} className="glass-card text-center" style={{ padding: 12 }}>
                    <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--accent-blue)' }}>
                      ${typeof info === 'object' ? info.amount?.toLocaleString() || '0' : info}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'capitalize' }}>{dept}</div>
                    {typeof info === 'object' && info.percentage && (
                      <div style={{ fontSize: '0.75rem', color: 'var(--accent-cyan)' }}>{info.percentage}%</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
          {finStrat.profitability_analysis && (
            <div className="mt-4" style={{ padding: 16, background: 'rgba(59, 130, 246, 0.1)', borderRadius: 'var(--radius-md)' }}>
              <strong>Profitability Analysis</strong>
              <div className="grid-2 mt-4">
                {Object.entries(finStrat.profitability_analysis).map(([k, v]) => (
                  <div key={k} style={{ display: 'flex', justifyContent: 'space-between', padding: '4px 0' }}>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>{k.replace(/_/g, ' ')}</span>
                    <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>{typeof v === 'number' ? v.toLocaleString() : v}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
          {finStrat.cash_flow_forecast && (
            <div className="mt-4">
              <strong>Cash Flow Forecast:</strong>
              <div style={{ overflowX: 'auto', marginTop: 12 }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                  <thead>
                    <tr>
                      {['Month', 'Revenue', 'Expenses', 'Net', 'Cumulative'].map(h => (
                        <th key={h} style={{ padding: '8px 12px', borderBottom: '1px solid var(--border-glass)', color: 'var(--text-muted)', fontWeight: 500, textAlign: 'right' }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {finStrat.cash_flow_forecast.map((r, i) => (
                      <tr key={i}>
                        <td style={{ padding: '8px 12px', textAlign: 'right' }}>{r.month}</td>
                        <td style={{ padding: '8px 12px', textAlign: 'right', color: 'var(--accent-green)' }}>${(r.revenue || 0).toLocaleString()}</td>
                        <td style={{ padding: '8px 12px', textAlign: 'right', color: 'var(--accent-red)' }}>${(r.expenses || 0).toLocaleString()}</td>
                        <td style={{ padding: '8px 12px', textAlign: 'right', color: (r.net || 0) >= 0 ? 'var(--accent-green)' : 'var(--accent-red)' }}>${(r.net || 0).toLocaleString()}</td>
                        <td style={{ padding: '8px 12px', textAlign: 'right', fontWeight: 600 }}>${(r.cumulative || 0).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
          {!finStrat.budget_allocation && <div style={{ color: 'var(--text-muted)' }}>Financial plan will appear after agents complete processing...</div>}
        </div>
      )}

      {activeTab === 'activity' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 16 }}>📋 Agent Activity Feed</h3>
          <div className="activity-feed">
            {messages.length > 0 ? messages.slice().reverse().map((msg, i) => (
              <div key={i} className="activity-item">
                <div className="activity-dot" style={{
                  background: msg.type === 'TASK' ? 'var(--accent-purple)' :
                    msg.type === 'REPORT' ? 'var(--accent-green)' :
                    msg.type === 'ALERT' ? 'var(--accent-red)' :
                    msg.type === 'ACTIVITY' ? 'var(--accent-cyan)' : 'var(--text-muted)'
                }} />
                <div className="activity-content">
                  <div className="activity-text">
                    <strong style={{ color: 'var(--accent-purple)' }}>{msg.source}</strong>
                    {msg.target && msg.target !== 'broadcast' && (
                      <span style={{ color: 'var(--text-muted)' }}> → {msg.target}</span>
                    )}
                    <span style={{ marginLeft: 8, padding: '2px 8px', background: 'var(--bg-tertiary)', borderRadius: 4, fontSize: '0.7rem' }}>
                      {msg.type}
                    </span>
                  </div>
                  <div className="activity-time">{msg.timestamp?.split('T')[1]?.split('.')[0] || ''}</div>
                </div>
              </div>
            )) : (
              <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: 40 }}>
                Activity will appear here as agents work...
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'simulate' && (
        <div className="glass-card">
          <h3 style={{ marginBottom: 8 }}>🧪 Business Simulation (Sandbox Mode)</h3>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 20, fontSize: '0.9rem' }}>Test your business outcomes risk-free before spending real money.</p>
          <div style={{ display: 'flex', gap: 12, marginBottom: 20 }}>
            {[30, 60, 90].map(days => (
              <button
                key={days}
                className="btn btn-primary"
                disabled={simLoading}
                onClick={async () => {
                  setSimLoading(true)
                  try {
                    const res = await fetch(`${API_BASE}/api/company/${companyId}/simulate`, {
                      method: 'POST', headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({ days }),
                    })
                    const data = await res.json()
                    setSimResult(data.data?.results || data.data || {})
                  } catch (e) { console.error(e) }
                  setSimLoading(false)
                }}
              >
                {simLoading ? '⏳' : `Simulate ${days} Days`}
              </button>
            ))}
          </div>
          {simResult && (
            <div>
              {simResult.simulation_summary && (
                <div style={{ padding: 16, background: 'rgba(139, 92, 246, 0.1)', borderRadius: 'var(--radius-md)', marginBottom: 16 }}>
                  <strong>Summary:</strong>
                  <p style={{ color: 'var(--text-secondary)', marginTop: 4 }}>{simResult.simulation_summary}</p>
                  {simResult.success_probability && (
                    <div style={{ marginTop: 8 }}>
                      <strong style={{ color: simResult.success_probability > 60 ? 'var(--accent-green)' : 'var(--accent-amber)' }}>
                        Success Probability: {simResult.success_probability}%
                      </strong>
                    </div>
                  )}
                </div>
              )}
              {simResult.scenarios && (
                <div className="grid-3" style={{ marginBottom: 16 }}>
                  {Object.entries(simResult.scenarios).map(([key, val]) => (
                    <div key={key} className="glass-card text-center" style={{ padding: 16 }}>
                      <div style={{ fontSize: '0.8rem', textTransform: 'uppercase', color: key === 'optimistic' ? 'var(--accent-green)' : key === 'pessimistic' ? 'var(--accent-red)' : 'var(--accent-blue)', marginBottom: 8 }}>{key}</div>
                      <div style={{ fontSize: '1.3rem', fontWeight: 700 }}>${(val.revenue || 0).toLocaleString()}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>revenue</div>
                      <div style={{ fontSize: '1rem', fontWeight: 600, marginTop: 4 }}>{val.customers || 0} customers</div>
                      {val.probability && <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 4 }}>{val.probability} likely</div>}
                    </div>
                  ))}
                </div>
              )}
              {simResult.cumulative_metrics && (
                <div style={{ marginBottom: 16 }}>
                  <strong>Cumulative Metrics:</strong>
                  <div className="grid-3 mt-4">
                    {Object.entries(simResult.cumulative_metrics).map(([k, v]) => (
                      <div key={k} className="glass-card metric-card" style={{ padding: 10 }}>
                        <div className="metric-value" style={{ fontSize: '1.1rem' }}>{typeof v === 'number' ? (k.includes('revenue') || k.includes('profit') || k.includes('cost') || k.includes('expenses') ? '$' : '') + v.toLocaleString() : v}{k.includes('rate') || k.includes('roi') || k.includes('percentage') ? '%' : ''}</div>
                        <div className="metric-label">{k.replace(/_/g, ' ')}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {simResult.risk_factors && simResult.risk_factors.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <strong>⚠️ Risk Factors:</strong>
                  <div className="mt-4" style={{ display: 'grid', gap: 6 }}>
                    {simResult.risk_factors.map((r, i) => (
                      <div key={i} style={{ padding: 10, background: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--accent-amber)', fontSize: '0.85rem' }}>
                        <div style={{ fontWeight: 500 }}>{r.risk}</div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: 2 }}>Mitigation: {r.mitigation}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {simResult.pivot_recommendations && simResult.pivot_recommendations.length > 0 && (
                <div>
                  <strong>🔄 Pivot Recommendations:</strong>
                  <div className="mt-4" style={{ display: 'grid', gap: 6 }}>
                    {simResult.pivot_recommendations.map((p, i) => (
                      <div key={i} style={{ padding: 10, background: 'var(--bg-secondary)', borderRadius: 'var(--radius-sm)', borderLeft: '3px solid var(--accent-purple)', fontSize: '0.85rem' }}>
                        <div><strong>If:</strong> {p.trigger}</div>
                        <div style={{ color: 'var(--accent-cyan)' }}><strong>Then:</strong> {p.action}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* CEO Review */}
      {results.ceo_review?.review && (
        <div className="glass-card mt-4">
          <h3 style={{ marginBottom: 16 }}>👔 CEO Performance Review</h3>
          <div className="report-content">
            {results.ceo_review.review}
          </div>
        </div>
      )}
    </div>
  )
}

// ─── Loading Screen ───
function LoadingScreen({ companyName }) {
  const [statusText, setStatusText] = useState('Initializing AI agents...')
  const stages = [
    '🧠 CEO Agent creating strategic plan...',
    '📢 Marketing Agent building campaigns...',
    '🤝 Sales Agent designing pipeline...',
    '⚙️ Operations Agent planning workflows...',
    '💰 Finance Agent projecting revenue...',
    '📊 CEO reviewing all department outputs...',
  ]

  useEffect(() => {
    let i = 0
    const interval = setInterval(() => {
      setStatusText(stages[i % stages.length])
      i++
    }, 8000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="loading-overlay">
      <div className="spinner" />
      <div style={{ textAlign: 'center' }}>
        <h2 style={{ marginBottom: 8 }}>Launching {companyName || 'AI Company'}...</h2>
        <div className="loading-text">{statusText}</div>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: 16 }}>
          This may take a few minutes as each agent thinks through strategy using the LLM.
        </p>
      </div>
    </div>
  )
}

// ─── AI Founder Mode ───
function FounderMode({ onLaunch }) {
  const [idea, setIdea] = useState('')
  const [founderLoading, setFounderLoading] = useState(false)
  const [preview, setPreview] = useState(null)

  const handleGenerate = async () => {
    if (!idea.trim()) return
    setFounderLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/founder/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ idea }),
      })
      const data = await res.json()
      setPreview(data.data?.company || {})
    } catch (e) { console.error(e) }
    setFounderLoading(false)
  }

  const handleLaunchFromIdea = () => {
    if (!preview) return
    onLaunch({
      company_name: preview.company_name || 'AI Company',
      product: preview.product || idea,
      audience: preview.audience || 'General audience',
      budget: preview.budget || '5000',
      template: preview.template || 'general',
    })
  }

  return (
    <div style={{ maxWidth: 700, margin: '0 auto' }}>
      <div className="text-center mb-8">
        <h1 style={{ fontSize: '2rem', marginBottom: 8 }}>⚡ AI Founder Mode</h1>
        <p style={{ color: 'var(--text-secondary)' }}>Type one sentence. We'll create your entire company.</p>
      </div>

      <div className="glass-card">
        <div className="form-group">
          <label className="form-label">Your Business Idea (One Sentence)</label>
          <input
            className="form-input"
            placeholder='e.g., "Start a fitness brand for college students"'
            value={idea}
            onChange={e => setIdea(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleGenerate()}
            style={{ fontSize: '1.1rem', padding: '18px' }}
          />
        </div>
        <button
          className="btn btn-primary"
          onClick={handleGenerate}
          disabled={founderLoading || !idea.trim()}
          style={{ width: '100%', justifyContent: 'center', fontSize: '1.05rem' }}
        >
          {founderLoading ? '🧠 AI is thinking...' : '⚡ Generate Company'}
        </button>
      </div>

      {preview && (
        <div className="glass-card mt-4" style={{ animation: 'slideIn 0.4s ease' }}>
          <h2 style={{ marginBottom: 4 }}>{preview.company_name || 'AI Company'}</h2>
          {preview.tagline && <p style={{ color: 'var(--accent-cyan)', fontStyle: 'italic', marginBottom: 16 }}>"{preview.tagline}"</p>}

          <div style={{ display: 'grid', gap: 12 }}>
            {[['Product', preview.product], ['Audience', preview.audience], ['Template', preview.template], ['Revenue Streams', (preview.revenue_streams || []).join(', ')]].
              filter(([, v]) => v).map(([label, value]) => (
              <div key={label} style={{ padding: '10px 0', borderBottom: '1px solid var(--border-glass)' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 2 }}>{label}</div>
                <div style={{ fontSize: '0.95rem' }}>{value}</div>
              </div>
            ))}
          </div>

          {preview.unique_selling_points && (
            <div className="mt-4">
              <strong>Unique Selling Points:</strong>
              <div className="mt-4" style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                {preview.unique_selling_points.map((u, i) => (
                  <span key={i} style={{ padding: '4px 12px', background: 'rgba(139, 92, 246, 0.15)', border: '1px solid rgba(139, 92, 246, 0.3)', borderRadius: 20, fontSize: '0.8rem' }}>✨ {u}</span>
                ))}
              </div>
            </div>
          )}

          {preview.elevator_pitch && (
            <div className="mt-4" style={{ padding: 16, background: 'rgba(34, 197, 94, 0.08)', borderRadius: 'var(--radius-md)', borderLeft: '3px solid var(--accent-green)' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--accent-green)', fontWeight: 600, marginBottom: 4 }}>ELEVATOR PITCH</div>
              <p style={{ fontStyle: 'italic', lineHeight: 1.6 }}>"{preview.elevator_pitch}"</p>
            </div>
          )}

          <div className="text-center mt-8">
            <button className="btn btn-launch" onClick={handleLaunchFromIdea}>
              🚀 Launch This Company with AI Agents
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

// ─── Main App ───
function App() {
  const [page, setPage] = useState('landing')
  const [companyId, setCompanyId] = useState(null)
  const [launchResult, setLaunchResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [companyName, setCompanyName] = useState('')

  const handleLaunch = async (form) => {
    setLoading(true)
    setCompanyName(form.company_name)

    try {
      const createRes = await fetch(`${API_BASE}/api/company/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      const createData = await createRes.json()
      const cId = createData.data?.company_id
      setCompanyId(cId)

      const launchRes = await fetch(`${API_BASE}/api/company/${cId}/launch`, {
        method: 'POST',
      })
      const launchData = await launchRes.json()
      setLaunchResult(launchData.data || launchData)
      setPage('dashboard')
    } catch (error) {
      console.error('Launch failed:', error)
      alert('Failed to launch company. Make sure the backend is running on port 8000.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-layout">
      {loading && <LoadingScreen companyName={companyName} />}

      <header className="app-header">
        <div className="app-logo" onClick={() => setPage('landing')} style={{ cursor: 'pointer' }}>
          <div className="app-logo-icon">🤖</div>
          <span>AutoCorp AI</span>
        </div>
        <nav className="app-nav">
          <button className={`nav-btn ${page === 'landing' ? 'active' : ''}`} onClick={() => setPage('landing')}>Home</button>
          <button className={`nav-btn ${page === 'founder' ? 'active' : ''}`} onClick={() => setPage('founder')}>⚡ AI Founder</button>
          <button className={`nav-btn ${page === 'wizard' ? 'active' : ''}`} onClick={() => setPage('wizard')}>New Company</button>
          {companyId && (
            <button className={`nav-btn ${page === 'dashboard' ? 'active' : ''}`} onClick={() => setPage('dashboard')}>
              Dashboard
            </button>
          )}
        </nav>
      </header>

      <main className="app-main">
        {page === 'landing' && <LandingPage onGetStarted={() => setPage('wizard')} onFounderMode={() => setPage('founder')} />}
        {page === 'founder' && <FounderMode onLaunch={handleLaunch} />}
        {page === 'wizard' && <CompanyWizard onLaunch={handleLaunch} />}
        {page === 'dashboard' && companyId && (
          <CommandCenter companyId={companyId} launchResult={launchResult} />
        )}
      </main>
    </div>
  )
}

export default App
