## 1. Backend API - Combined Analyze Endpoint

- [x] 1.1 Create `/api/analyze` POST endpoint in `api/routers/analysis.py`
- [x] 1.2 Implement auto-training logic when model doesn't exist
- [x] 1.3 Add position recommendation calculation based on state
- [x] 1.4 Create response schema with data + state + recommendation

## 2. Backend API - Combined Strategy Run Endpoint

- [x] 2.1 Create `/api/strategy/run` POST endpoint in `api/routers/strategy.py`
- [x] 2.2 Implement sequential task: train model → run backtest
- [x] 2.3 Add phase tracking (training vs backtest) in task status
- [x] 2.4 Create strategy history storage (JSON file based)
- [x] 2.5 Implement `/api/strategy/history` GET and DELETE endpoints

## 3. Frontend - Layout and Navigation

- [x] 3.1 Create new top navigation component with two tabs
- [x] 3.2 Update root layout to use top navigation
- [x] 3.3 Remove sidebar navigation from DashboardLayout
- [x] 3.4 Update layout metadata and styling

## 4. Frontend - Market Insight Page

- [x] 4.1 Create `/app/insight/page.tsx` with search component
- [x] 4.2 Implement stock search with time range buttons
- [x] 4.3 Add stats cards grid (price, change, volume, volatility)
- [x] 4.4 Integrate TradingView chart for K-line display
- [x] 4.5 Add market state display with color coding
- [x] 4.6 Add recommended position card
- [x] 4.7 Implement state history timeline component
- [x] 4.8 Connect to `/api/analyze` endpoint

## 5. Frontend - Strategy Lab Page

- [x] 5.1 Create `/app/lab/page.tsx` with configuration form
- [x] 5.2 Implement unified form (symbol, periods, cash, commission, components)
- [x] 5.3 Add "Train and Backtest" button with progress display
- [x] 5.4 Create results display section (metrics, equity curve, trades)
- [x] 5.5 Implement strategy history list component
- [x] 5.6 Add strategy comparison feature
- [x] 5.7 Connect to `/api/strategy/run` and history endpoints

## 6. Frontend - Cleanup and Routing

- [x] 6.1 Update root page to redirect to `/insight`
- [x] 6.2 Remove old page files (`/data`, `/models`, `/backtest`, `/results`, `/status`)
- [x] 6.3 Update API client in `lib/api.ts` with new endpoints
- [x] 6.4 Delete unused components

## 7. Testing and Verification

- [x] 7.1 Test market insight flow: search → display data → show state → recommend position
- [x] 7.2 Test strategy lab flow: configure → train → backtest → display results
- [x] 7.3 Test strategy history: save → list → load → delete
- [x] 7.4 Verify navigation between two pages
- [x] 7.5 Check responsive layout at 1280px+ width
