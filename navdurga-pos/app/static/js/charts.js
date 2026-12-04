/**
 * Navdurga Selection POS — Chart.js Initialization
 */

function initDashboardCharts(monthlyData) {
    // 1. Monthly Revenue Line Chart
    const revCtx = document.getElementById('revenueChart');
    if (revCtx) {
        const labels = monthlyData.map(d => d.month);
        const data = monthlyData.map(d => d.total);

        // Gradient color for line chart
        const ctx = revCtx.getContext('2d');
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(79, 70, 229, 0.3)');
        gradient.addColorStop(1, 'rgba(79, 70, 229, 0.0)');

        new Chart(revCtx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Monthly Revenue (₹)',
                    data: data,
                    borderColor: '#4F46E5',
                    borderWidth: 3,
                    backgroundColor: gradient,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#4F46E5',
                    pointRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: 'rgba(0, 0, 0, 0.05)' },
                        ticks: { color: '#64748b', font: { family: 'Inter' } }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#64748b', font: { family: 'Inter' } }
                    }
                }
            }
        });
    }

    // 2. Daily Sales Bar Chart (Last 7 Days)
    const dailyCtx = document.getElementById('dailyChart');
    if (dailyCtx) {
        fetch('/api/chart/daily-sales')
            .then(res => res.json())
            .then(chartData => {
                new Chart(dailyCtx, {
                    type: 'bar',
                    data: {
                        labels: chartData.labels,
                        datasets: [{
                            label: 'Daily Sales (₹)',
                            data: chartData.data,
                            backgroundColor: '#8B5CF6',
                            borderRadius: 6,
                            maxBarThickness: 24
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                grid: { color: 'rgba(0, 0, 0, 0.05)' },
                                ticks: { color: '#64748b', font: { family: 'Inter' } }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: '#64748b', font: { family: 'Inter' } }
                            }
                        }
                    }
                });
            });
    }
}
