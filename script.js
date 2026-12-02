const chartsContainer = document.getElementById('charts');

// Reads from results-files.json, which contains a list of all our results JSON files
fetch('./results-files.json')
  .then(function(response) {
    if (!response.ok) {
      throw new Error(`Request failed: ${response.status}`);
    }
    return response.json();
  })
  .then(function(files) {
    if (!Array.isArray(files) || !files.every(function(file) {
      return typeof file === 'string';
    })) {
      throw new Error('Expected the results file list to contain an array of filenames.');
    }

    return Promise.all(files.map(function(file) {
      return fetch(file)
        .then(function(response) {
          if (!response.ok) {
            throw new Error(`Request failed: ${response.status}`);
          }
          return response.json();
        })
        .then(function(results) {
          if (!Array.isArray(results)) {
            throw new Error('Expected the results JSON to contain an array.');
          }
          return results;
        })
        .catch(function(error) {
          console.error(`Could not load results from ${file}:`, error);
          return [];
        });
    }));
  })
  // Creates charts for every result in the results file
  .then(function(resultSets) {
    let chartIndex = 0;
    resultSets.forEach(function(results) {
      if (results.length === 0) {
        return;
      }

      createFileTitle(results[0].configuration);
      results.forEach(function(result) {
        createChart(result, chartIndex);
        chartIndex += 1;
      });
    });
  })
  .catch(function(error) {
    console.error('Could not load results file list:', error);
  });


function createFileTitle(config) {
  const heading = document.createElement('h1');

  heading.className = 'file-title';
  heading.textContent = `${config.agent_1} vs. ${config.agent_2}`;
  chartsContainer.appendChild(heading);
}

// Draws a chart
function createChart(result, index) {
  // Get the configuration information and metrics for both agents
  const config = result.configuration;
  const metricType1 = getMetricType(config.agent_1);
  const metricType2 = getMetricType(config.agent_2);
  const title = `${config.agent_1} (${metricType1} ${config.agent_metric_1}) vs. ${config.agent_2} (${metricType2} ${config.agent_metric_2})`;
  const card = document.createElement('section');
  const heading = document.createElement('h2');
  const chartArea = document.createElement('div');
  const canvas = document.createElement('canvas');
  const startingPositionChartArea = document.createElement('div');
  const startingPositionCanvas = document.createElement('canvas');

  card.className = 'chart-card';
  heading.id = `chart-title-${index}`;
  heading.textContent = title;
  chartArea.className = 'chart-canvas';
  chartArea.appendChild(canvas);
  startingPositionChartArea.className = 'chart-canvas starting-position-chart';
  startingPositionChartArea.appendChild(startingPositionCanvas);
  card.appendChild(heading);
  card.appendChild(chartArea);
  card.appendChild(startingPositionChartArea);
  chartsContainer.appendChild(card);

  // Create charts using Chart.js
  // Pie chart displaying the number of wins for each agent and the number of draws
  new Chart(canvas, {
    type: 'pie',
    data: {
      labels: [
        `${config.agent_1} Wins (${metricType1} ${config.agent_metric_1})`,
        `${config.agent_2} Wins(${metricType2} ${config.agent_metric_2})`,
        `Draws`
      ],
      datasets: [ {
        data: [result.agent_1.wins, result.agent_2.wins, result.agent_1.draws],
        backgroundColor: [
        'rgba(248, 92, 214, 0.8)',
        'rgba(99, 203, 255, 0.8)',
        'rgba(151, 32, 202, 0.8)'
      ]
      }]
    },
    options: {
      animation: {
        animateRotate: true
      }
    }
  })

  // Bar chart displaying number of wins for the starting player
  new Chart(startingPositionCanvas, {
    type: 'bar',
    data: {
      labels: ['First-Player Wins'],
      datasets: [
        {
          label: 'First-player wins',
          data: [result.starting_position.first_player_wins],
          backgroundColor: 'rgba(192, 174, 75, 0.8)',
          borderColor: 'rgb(192, 151, 75)',
          borderWidth: 1
        }
      ]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false
        }
      },
      scales: {
        x: {
          min: 0,
          max: 30,
          beginAtZero: true,
          ticks: {
            precision: 0
          }
        }
      }
    }
  })

  const metricAgentLabels = [
    `${config.agent_1} (${metricType1} ${config.agent_metric_1})`,
    `${config.agent_2} (${metricType2} ${config.agent_metric_2})`
  ];
  const metricCharts = [
    {
      title: 'Average Runtime (seconds)',
      values: [result.agent_1.average_runtime, result.agent_2.average_runtime],
      precision: 2
    },
    {
      title: 'Average Plies',
      values: [result.agent_1.average_plies, result.agent_2.average_plies],
      precision: 0
    },
    {
      title: 'Total Runtime (seconds)',
      values: [result.agent_1.total_runtime, result.agent_2.total_runtime],
      precision: 2
    },
    {
      title: 'Total Plies',
      values: [result.agent_1.total_plies, result.agent_2.total_plies],
      precision: 0
    }
  ];

  metricCharts.forEach(function(metric) {
    const metricHeading = document.createElement('h3');
    const metricChartArea = document.createElement('div');
    const metricCanvas = document.createElement('canvas');

    metricHeading.className = 'metric-chart-title';
    metricHeading.textContent = metric.title;
    metricChartArea.className = 'chart-canvas metric-chart';
    metricCanvas.setAttribute('aria-label', metric.title);
    metricChartArea.appendChild(metricCanvas);
    card.appendChild(metricHeading);
    card.appendChild(metricChartArea);

    new Chart(metricCanvas, {
      type: 'bar',
      data: {
        labels: metricAgentLabels,
        datasets: [
          {
            label: metric.title,
            data: metric.values,
            backgroundColor: [
              'rgba(97, 192, 75, 0.6)',
              'rgba(255, 185, 99, 0.6)'
            ],
            borderColor: [
              'rgb(75, 192, 79)',
              'rgb(255, 177, 99)'
            ],
            borderWidth: 1
          }
        ]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        },
        scales: {
          x: {
            beginAtZero: true,
            ticks: {
              precision: metric.precision
            }
          }
        }
      }
    });
  });
}

function getMetricType(agentName) {
  switch (agentName) {
    case 'Alpha-Beta':
    case 'Expectimax':
    case 'Minimax':
      return 'depth:';
    case 'MCTS':
      return 'simulations:';
    case 'Q-Learning':
      return 'training length:';
    default:
      return 'metric';
  }
}