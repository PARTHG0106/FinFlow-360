document.addEventListener("DOMContentLoaded", async () => {
    
    // --- Navigation Logic ---
    const navItems = document.querySelectorAll('.nav-item');
    const pages = document.querySelectorAll('.page-section');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = item.getAttribute('data-target');
            
            // Update active nav state
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');

            // Update active page
            pages.forEach(page => {
                if(page.id === targetId) {
                    page.style.display = 'block';
                    page.classList.add('active');
                } else {
                    page.style.display = 'none';
                    page.classList.remove('active');
                }
            });
        });
    });

    // --- Lineage Explorer Logic ---
    const lineageNodes = document.querySelectorAll('.lineage-node');
    const lineageDetails = document.getElementById('lineage-details');
    const lineageMeta = {
        "source": "<h3>CSV Sources</h3><p>Transactions: 1.1M rows<br>Quality: Raw<br>Format: .csv</p>",
        "transform": "<h3>Validation & Clean</h3><p>Airflow Task: clean_data<br>Rows Dropped: 12 (Negative amounts)<br>Nulls Imputed: 405</p>",
        "warehouse": "<h3>Star Schema</h3><p>Table: fact_transactions<br>Location: PostgreSQL / banking_dw<br>Updated: Today</p>",
        "analytics": "<h3>Dashboard</h3><p>Views and API endpoints powering this UI.<br>Latency: < 100ms</p>"
    };

    lineageNodes.forEach(node => {
        node.addEventListener('click', () => {
            const type = node.classList[1]; // e.g. source, transform
            if(lineageMeta[type]) {
                lineageDetails.innerHTML = lineageMeta[type];
            }
        });
    });

    try {
        // Common Chart.js options for dark mode
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.font.family = "'Inter', sans-serif";
        const colors = ['rgba(59, 130, 246, 0.8)', 'rgba(139, 92, 246, 0.8)', 'rgba(236, 72, 153, 0.8)', 'rgba(16, 185, 129, 0.8)', 'rgba(245, 158, 11, 0.8)'];

        // --- Fetch Overview Stats ---
        fetch('/api/stats/overview').then(r=>r.json()).then(data => {
            document.getElementById('total-customers').innerText = data.total_customers.toLocaleString();
            document.getElementById('total-transactions').innerText = data.total_transactions.toLocaleString();
            document.getElementById('total-volume').innerText = '₹' + (data.total_volume / 1000000).toFixed(2) + 'M';
        });

        // --- Fetch Pipeline Monitor Stats ---
        fetch('/api/pipeline/monitor').then(r=>r.json()).then(data => {
            document.getElementById('pipe-status').innerText = data.status;
            document.getElementById('pipe-last-run').innerText = data.last_successful_run;
            document.getElementById('pipe-dq').innerText = data.dq_score + '%';
            document.getElementById('pipe-rows').innerText = data.rows_processed.toLocaleString();

            const dagContainer = document.getElementById('dag-viz');
            let dagHTML = '';
            data.dag_nodes.forEach((node, idx) => {
                dagHTML += `<div class="dag-node ${node.status}">${node.name}<small>${node.time}</small></div>`;
                if(idx < data.dag_nodes.length - 1) {
                    dagHTML += `<div class="dag-arrow">→</div>`;
                }
            });
            dagContainer.innerHTML = dagHTML;
        });

        // 2. Customer Segmentation
        fetch('/api/stats/segmentation').then(r=>r.json()).then(data => {
            new Chart(document.getElementById('segmentationChart').getContext('2d'), {
                type: 'doughnut',
                data: { labels: data.map(d => d.segment), datasets: [{ data: data.map(d => d.count), backgroundColor: colors, borderWidth: 0 }] },
                options: { responsive: true, plugins: { legend: { position: 'right' } } }
            });
        });

        // 3. Top Spenders
        fetch('/api/stats/top_spenders').then(r=>r.json()).then(data => {
            new Chart(document.getElementById('spendersChart').getContext('2d'), {
                type: 'bar',
                data: { labels: data.map(d => d.name.split(' ')[0]), datasets: [{ label: 'Total Spent (₹)', data: data.map(d => d.spent), backgroundColor: colors, borderRadius: 6 }] },
                options: { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { display: false } } }
            });
        });

        // 4. High Value Customers
        fetch('/api/stats/high_value').then(r=>r.json()).then(data => {
            new Chart(document.getElementById('highValueChart').getContext('2d'), {
                type: 'bar',
                data: { labels: data.map(d => d.name.split(' ')[0]), datasets: [{ label: 'Total Balance (₹)', data: data.map(d => d.balance), backgroundColor: colors, borderRadius: 6 }] },
                options: { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { display: false } } }
            });
        });

        // 5. Monthly Volume
        fetch('/api/stats/monthly_volume').then(r=>r.json()).then(data => {
            const ctx = document.getElementById('monthlyChart').getContext('2d');
            let grad = ctx.createLinearGradient(0, 0, 0, 400);
            grad.addColorStop(0, 'rgba(59, 130, 246, 0.5)'); grad.addColorStop(1, 'rgba(59, 130, 246, 0.0)');
            new Chart(ctx, {
                type: 'line',
                data: { labels: data.map(d => `${d.year}-${String(d.month).padStart(2, '0')}`), datasets: [{ label: 'Volume (₹)', data: data.map(d => d.amount), borderColor: '#3b82f6', backgroundColor: grad, fill: true, tension: 0.4 }] },
                options: { plugins: { legend: { display: false } }, scales: { x: { grid: { display: false } }, y: { grid: { color: 'rgba(255,255,255,0.05)' } } } }
            });
        });

        // 6. Revenue City
        fetch('/api/stats/revenue_city').then(r=>r.json()).then(data => {
            new Chart(document.getElementById('cityChart').getContext('2d'), {
                type: 'pie',
                data: { labels: data.map(d => d.city), datasets: [{ data: data.map(d => d.revenue), backgroundColor: colors, borderWidth: 0 }] },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });
        });

        // 7. Revenue Account Type
        fetch('/api/stats/revenue_account').then(r=>r.json()).then(data => {
            new Chart(document.getElementById('accountTypeChart').getContext('2d'), {
                type: 'doughnut',
                data: { labels: data.map(d => d.account_type), datasets: [{ data: data.map(d => d.revenue), backgroundColor: [colors[1], colors[2], colors[0]], borderWidth: 0 }] },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });
        });

        // 8. Tables
        fetch('/api/stats/low_balance').then(r=>r.json()).then(data => {
            const tbody = document.querySelector('#lowBalanceTable tbody');
            data.forEach(d => { tbody.innerHTML += `<tr><td>${d.name}</td><td class="text-warning">₹${d.balance.toLocaleString('en-IN', {maximumFractionDigits:2})}</td></tr>`; });
        });

        fetch('/api/stats/high_freq').then(r=>r.json()).then(data => {
            const tbody = document.querySelector('#highFreqTable tbody');
            data.forEach(d => { tbody.innerHTML += `<tr><td>${d.name}</td><td><span class="text-warning">${d.count}</span> tx</td></tr>`; });
        });

        fetch('/api/stats/large_transactions').then(r=>r.json()).then(data => {
            const tbody = document.querySelector('#suspiciousTable tbody');
            data.forEach(d => { tbody.innerHTML += `<tr><td>${d.name}</td><td>${d.date}</td><td class="text-warning">₹${d.amount.toLocaleString('en-IN', {maximumFractionDigits:2})}</td></tr>`; });
        }).catch(e => console.error("Large transactions fetch error:", e));

        // --- Phase 4: Customer 360 Logic ---
        const loadCustomer360 = async (query = "") => {
            const res = await fetch(`/api/customer/search?query=${encodeURIComponent(query)}`);
            const data = await res.json();
            if(data.error) {
                alert(data.error);
                return;
            }
            
            // Populate Profile
            document.getElementById('c-name').innerText = data.profile.name;
            document.getElementById('c-initial').innerText = data.profile.name.charAt(0);
            document.getElementById('c-id').innerText = data.profile.customer_id;
            document.getElementById('c-age').innerText = data.profile.age;
            document.getElementById('c-city').innerText = data.profile.city;
            document.getElementById('c-job').innerText = data.profile.occupation;
            document.getElementById('c-income').innerText = '₹' + data.profile.annual_income.toLocaleString('en-IN');
            document.getElementById('c-credit').innerText = data.profile.credit_score;

            // Populate Insights
            document.getElementById('c-risk').innerText = data.insights.risk_score + ' Risk';
            document.getElementById('c-risk').className = data.insights.risk_score === 'Low' ? 'text-positive' : 'text-warning';
            document.getElementById('c-segment').innerText = 'Segment: ' + data.insights.segment;
            document.getElementById('c-product').innerText = 'Rec: ' + data.insights.recommended_product;
            document.getElementById('c-ltv').innerText = '₹' + data.insights.ltv.toLocaleString('en-IN');

            // Populate Accounts
            const accTbody = document.querySelector('#c-accounts-table tbody');
            accTbody.innerHTML = '';
            data.accounts.forEach(a => {
                accTbody.innerHTML += `<tr><td>${a.account_type}</td><td>...${a.account_id.slice(-6)}</td><td class="text-positive">₹${a.balance.toLocaleString('en-IN', {maximumFractionDigits:2})}</td></tr>`;
            });

            // Populate Tx
            const txTbody = document.querySelector('#c-tx-table tbody');
            txTbody.innerHTML = '';
            data.transactions.forEach(t => {
                const color = t.transaction_type === 'Credit' ? 'text-positive' : 'text-main';
                txTbody.innerHTML += `<tr><td>${t.full_date.split(' ')[0]}</td><td>${t.merchant_category}</td><td class="${color}">${t.transaction_type}</td><td>₹${t.amount.toLocaleString('en-IN', {maximumFractionDigits:2})}</td></tr>`;
            });
        };

        // Load default customer on tab switch
        document.querySelector('[data-target="c360-page"]').addEventListener('click', () => {
            if(document.getElementById('c-id').textContent === '--') loadCustomer360();
        });

        document.getElementById('c360-btn').addEventListener('click', () => {
            const query = document.getElementById('c360-search').value;
            loadCustomer360(query);
        });

        // --- Phase 5: Fraud Center Logic ---
        const loadFraudCenter = async () => {
            const statsRes = await fetch('/api/fraud/stats');
            const stats = await statsRes.json();
            document.getElementById('fraud-flagged').innerText = stats.total_flagged.toLocaleString();
            document.getElementById('fraud-blocked').innerText = stats.blocked.toLocaleString();
            document.getElementById('fraud-review').innerText = stats.under_review.toLocaleString();
            document.getElementById('fraud-rate').innerText = stats.fraud_rate;

            const alertsRes = await fetch('/api/fraud/alerts');
            const alerts = await alertsRes.json();
            const tbody = document.querySelector('#fraud-alerts-table tbody');
            tbody.innerHTML = '';
            alerts.forEach(a => {
                tbody.innerHTML += `<tr>
                    <td>${a.name}</td>
                    <td class="text-warning" style="font-weight:700;">₹${parseFloat(a.amount).toLocaleString('en-IN')}</td>
                    <td>${a.merchant_category}</td>
                    <td><span style="background:rgba(239,68,68,0.15); padding:0.2rem 0.6rem; border-radius:4px; font-size:0.75rem; color:var(--warning); font-weight:600; text-transform:uppercase;">${a.reason}</span></td>
                    <td><button class="btn" style="background:transparent; border:1px solid var(--warning); color:var(--warning); padding:0.3rem 0.8rem; font-size:0.75rem;">Review</button></td>
                </tr>`;
            });

            // Mock Fraud Category Chart
            const ctx = document.getElementById('fraudCategoryChart');
            if(window.fraudChart) window.fraudChart.destroy();
            window.fraudChart = new Chart(ctx.getContext('2d'), {
                type: 'polarArea',
                data: {
                    labels: ['Large Transfer', 'Velocity Anomaly', 'High Risk Merchant', 'Location Mismatch'],
                    datasets: [{ data: [45, 25, 20, 10], backgroundColor: ['rgba(239, 68, 68, 0.7)', 'rgba(245, 158, 11, 0.7)', 'rgba(59, 130, 246, 0.7)', 'rgba(139, 92, 246, 0.7)'], borderWidth:0 }]
                },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });
        };

        // Load Fraud Center on tab switch
        document.querySelector('[data-target="fraud-page"]').addEventListener('click', () => {
            if(document.getElementById('fraud-flagged').textContent === '--') loadFraudCenter();
        });

    } catch (error) {
        console.error("Error fetching dashboard data:", error);
    }
});
