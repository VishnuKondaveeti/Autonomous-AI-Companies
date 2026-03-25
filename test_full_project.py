"""
═══════════════════════════════════════════════════════════
  AutoCorp AI — COMPREHENSIVE PROJECT TEST
  Tests every module: agents, orchestrator, memory, 
  message bus, simulation, AI founder, full launch flow
═══════════════════════════════════════════════════════════
"""
import sys
import time
import json

PASS = "✅ PASS"
FAIL = "❌ FAIL"
SKIP = "⏭️ SKIP"
results = []

def test(name, fn):
    print(f"\n{'═'*60}")
    print(f"  TEST: {name}")
    print(f"{'═'*60}")
    try:
        start = time.time()
        result = fn()
        elapsed = round(time.time() - start, 2)
        print(f"  {PASS} ({elapsed}s)")
        results.append((name, PASS, elapsed, result))
        return result
    except Exception as e:
        elapsed = round(time.time() - start, 2)
        print(f"  {FAIL}: {e}")
        results.append((name, FAIL, elapsed, str(e)))
        return None

# ─── TEST 1: Config & Settings ───
def test_config():
    from config.settings import settings
    assert settings.llm.PROVIDER == "ollama", f"Expected ollama, got {settings.llm.PROVIDER}"
    assert settings.llm.OLLAMA_MODEL == "deepseek-r1:7b"
    assert hasattr(settings, 'agents')
    assert hasattr(settings.agents, 'TEMPERATURES')
    print(f"  Provider: {settings.llm.PROVIDER}")
    print(f"  Model: {settings.llm.OLLAMA_MODEL}")
    print(f"  Agent temps: {settings.agents.TEMPERATURES}")
    return "Config valid"
test("1. Config & Settings", test_config)

# ─── TEST 2: Logger ───
def test_logger():
    from logs.logger import get_logger
    logger = get_logger("TestSuite")
    logger.info("Test log message")
    assert logger is not None
    return "Logger working"
test("2. Logger System", test_logger)

# ─── TEST 3: Memory Store (with fallback) ───
def test_memory():
    from orchestration.memory_store import MemoryStore
    ms = MemoryStore()
    print(f"  Backend: {ms.backend}")
    
    # Store something
    ms.store("Marketing campaign for Gen Z was very effective", 
             metadata={"agent": "marketing", "type": "learning"},
             collection_name="test_collection")
    
    # Query it back
    results = ms.query("marketing campaign", collection_name="test_collection", n_results=3)
    print(f"  Stored & queried: {len(results)} results")
    assert len(results) > 0, "Memory query returned no results"
    assert "Gen Z" in results[0], "Retrieved memory doesn't match stored content"
    return f"Memory working ({ms.backend})"
test("3. Memory Store (ChromaDB/Fallback)", test_memory)

# ─── TEST 4: Message Bus ───
def test_message_bus():
    from orchestration.message_bus import MessageBus
    bus = MessageBus()
    received = []
    
    def handler(msg):
        received.append(msg)
    
    bus.subscribe("TEST_EVENT", handler)
    bus.publish({"type": "TEST_EVENT", "data": "hello", "source": "test"})
    
    assert len(received) == 1, f"Expected 1 message, got {len(received)}"
    assert received[0]["data"] == "hello"
    print(f"  Published & received: {received[0]}")
    
    history = bus.get_history()
    assert len(history) >= 1
    print(f"  Message history: {len(history)} messages")
    return "Pub/sub working"
test("4. Message Bus (Pub/Sub)", test_message_bus)

# ─── TEST 5: LLM Client ───
def test_llm():
    from agents.llm_client import LLMClient
    llm = LLMClient()
    print(f"  Provider: {llm.provider}, Model: {llm.model}")
    
    # Quick LLM test
    print("  Generating response (this may take 30-60s)...")
    response = llm.generate(
        prompt="In exactly one sentence, what is a SaaS business?",
        system_prompt="Be concise. One sentence max.",
        temperature=0.3
    )
    print(f"  LLM response: {response[:150]}...")
    assert len(response) > 10, "Response too short"
    return f"LLM responding ({len(response)} chars)"
test("5. LLM Client (Ollama)", test_llm)

# ─── TEST 6: Base Agent (CEO) ───
def test_ceo_agent():
    from agents.ceo_agent import CEOAgent
    from orchestration.memory_store import MemoryStore
    from orchestration.message_bus import MessageBus
    
    bus = MessageBus()
    mem = MemoryStore()
    ceo = CEOAgent(company_id="test-001", message_bus=bus, memory_store=mem)
    
    print(f"  Agent: {ceo.name} [{ceo.agent_id}]")
    print(f"  Role: {ceo.role_description[:80]}...")
    print(f"  Capabilities: {ceo.capabilities}")
    print(f"  Temperature: {ceo.temperature}")
    
    # Test thinking
    print("  CEO thinking about strategy (30-90s)...")
    response = ceo.think(
        "Create a 3-point strategy for a fitness SaaS company targeting college students with a $3000/mo budget.",
        context="Company: FitPro AI | Product: AI fitness tracker | Audience: Students 18-25"
    )
    print(f"  Strategy: {response[:200]}...")
    assert len(response) > 50
    
    # Check state tracking
    status = ceo.get_status()
    print(f"  State: {status['state']}, Activities: {status['total_activities']}")
    assert status['total_activities'] > 0
    
    return f"CEO working ({status['total_activities']} activities logged)"
test("6. CEO Agent (Think + State)", test_ceo_agent)

# ─── TEST 7: Marketing Agent ───
def test_marketing_agent():
    from agents.marketing_agent import MarketingAgent
    from orchestration.memory_store import MemoryStore
    
    marketing = MarketingAgent(company_id="test-001", memory_store=MemoryStore())
    print(f"  Agent: {marketing.name}, Temp: {marketing.temperature}")
    
    # Test execute with a real task
    print("  Marketing executing campaign task (30-90s)...")
    result = marketing.safe_execute({
        "description": "Create a social media campaign for FitPro AI targeting college students",
        "company_context": "Budget: $3000/mo, Product: AI fitness tracking app"
    })
    
    print(f"  Result status: {result.get('status', 'unknown')}")
    print(f"  Execution time: {result.get('execution_time', '?')}s")
    if 'campaign' in result or 'output' in result:
        output = str(result.get('campaign', result.get('output', '')))[:200]
        print(f"  Output: {output}...")
    
    return f"Marketing working ({result.get('execution_time', '?')}s)"
test("7. Marketing Agent (Execute)", test_marketing_agent)

# ─── TEST 8: Simulation Engine ───
def test_simulation():
    from automation.simulation_engine import SimulationEngine
    engine = SimulationEngine()
    
    print("  Running 30-day simulation (30-90s)...")
    result = engine.simulate(
        product="AI fitness tracking app",
        audience="college students aged 18-25",
        budget=3000.0,
        days=30
    )
    
    print(f"  Success probability: {result.get('success_probability', '?')}%")
    print(f"  Scenarios: {list(result.get('scenarios', {}).keys())}")
    if 'risk_factors' in result:
        print(f"  Risk factors: {result['risk_factors'][:2]}")
    if 'pivot_recommendations' in result:
        print(f"  Pivot recs: {result['pivot_recommendations'][:1]}")
    
    return f"Simulation complete ({result.get('success_probability', '?')}% success)"
test("8. Simulation Engine (30 days)", test_simulation)

# ─── TEST 9: AI Founder Mode ───
def test_founder():
    from automation.simulation_engine import SimulationEngine
    engine = SimulationEngine()
    
    print("  AI Founder creating company from idea (30-90s)...")
    result = engine.founder_create("Start a premium coffee delivery service for tech workers")
    
    print(f"  Company name: {result.get('company_name', 'N/A')}")
    print(f"  Product: {result.get('product', 'N/A')}")
    print(f"  Target audience: {result.get('audience', 'N/A')}")
    if 'elevator_pitch' in result:
        print(f"  Pitch: {result['elevator_pitch'][:100]}...")
    
    return f"Founder created: {result.get('company_name', 'N/A')}"
test("9. AI Founder Mode", test_founder)

# ─── TEST 10: Company Manager ───
def test_company_manager():
    from api.company_manager import CompanyManager
    
    cm = CompanyManager()
    company = cm.create_company(
        name="TestBot Inc",
        product="AI chatbot for customer support",
        audience="small businesses",
        budget="2000",
        template="saas"
    )
    
    cid = company["company_id"]
    print(f"  Created: {company['company_name']} [{cid}]")
    
    # Check status
    status = cm.get_status(cid)
    print(f"  Status: state={status.get('state', '?')}")
    
    # Check agents
    agents = cm.get_agents(cid)
    print(f"  Agents: {len(agents)} registered")
    for a in agents:
        print(f"    - {a.get('name', '?')} [{a.get('state', '?')}]")
    
    # List all
    all_companies = cm.list_companies()
    print(f"  Total companies: {len(all_companies)}")
    
    return f"Manager working ({len(agents)} agents, {len(all_companies)} companies)"
test("10. Company Manager", test_company_manager)

# ─── TEST 11: Orchestrator (Full Launch) ───
def test_orchestrator():
    from api.company_manager import CompanyManager
    
    cm = CompanyManager()
    company = cm.create_company(
        name="LaunchTest Co",
        product="Online tutoring platform",
        audience="high school students",
        budget="5000",
        template="saas"
    )
    cid = company["company_id"]
    print(f"  Company: {company['company_name']} [{cid}]")
    
    # Launch - this runs the full 3-phase pipeline
    print("  Launching full AI pipeline (CEO → Marketing → Sales → Ops → Finance)...")
    print("  ⚠️  This calls the LLM for each of 5 agents. May take 3-8 minutes with deepseek-r1:7b")
    
    launch_result = cm.launch_company(cid)
    print(f"  Launch status: {launch_result.get('status', '?')}")
    
    if 'reports' in launch_result:
        for agent_name, report in launch_result['reports'].items():
            preview = str(report)[:80] if report else "empty"
            print(f"    {agent_name}: {preview}...")
    
    # Get dashboard
    dashboard = cm.get_dashboard(cid)
    print(f"  Dashboard: {list(dashboard.keys())}")
    
    return f"Launch complete: {launch_result.get('status', '?')}"
test("11. Orchestrator (Full 3-Phase Launch)", test_orchestrator)


# ═══════════════════════════════════════════════════════════
#                    FINAL REPORT
# ═══════════════════════════════════════════════════════════
print(f"\n\n{'═'*60}")
print(f"  FINAL TEST REPORT — AutoCorp AI")
print(f"{'═'*60}")

passed = sum(1 for _, s, _, _ in results if s == PASS)
failed = sum(1 for _, s, _, _ in results if s == FAIL)
total = len(results)
total_time = sum(t for _, _, t, _ in results)

for name, status, elapsed, detail in results:
    detail_short = str(detail)[:60] if detail else ""
    print(f"  {status} {name} ({elapsed}s) — {detail_short}")

print(f"\n  {'─'*50}")
print(f"  Total: {total} | Passed: {passed} | Failed: {failed}")
print(f"  Total time: {round(total_time, 1)}s ({round(total_time/60, 1)} min)")
print(f"{'═'*60}\n")

sys.exit(0 if failed == 0 else 1)
