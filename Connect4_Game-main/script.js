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
  // Creates a chart for every result in the results file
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

  card.className = 'chart-card';
  heading.id = `chart-title-${index}`;
  heading.textContent = title;
  chartArea.className = 'chart-canvas';
  chartArea.appendChild(canvas);
  card.appendChild(heading);
  card.appendChild(chartArea);
  chartsContainer.appendChild(card);

  // Create chart using Chart.js
  new Chart(canvas, {
    type: 'bar',
    data: {
      labels: [
        `${config.agent_1} (${metricType1} ${config.agent_metric_1})`,
        `${config.agent_2} (${metricType2} ${config.agent_metric_2})`
      ],
      datasets: [
        {
          label: 'Wins',
          data: [result.agent_1.wins, result.agent_2.wins],
          backgroundColor: [
            'rgba(192, 75, 167, 0.2)',
            'rgba(99, 245, 255, 0.2)'
          ],
          borderColor: [
            'rgb(192, 75, 157)',
            'rgb(99, 219, 255)'
          ],
          borderWidth: 1
        },
        {
          label: 'Losses',
          data: [result.agent_1.losses, result.agent_2.losses],
          backgroundColor: [
            'rgba(0, 122, 208, 0.2)',
            'rgba(255, 232, 99, 0.2)'
          ],
          borderColor: [
            'rgb(75, 139, 192)',
            'rgb(255, 213, 99)'
          ],
          borderWidth: 1
        },
        {
          label: 'Draws',
          data: [result.agent_1.draws, result.agent_2.draws],
          backgroundColor: [
            'rgba(157, 75, 192, 0.2)',
            'rgba(112, 255, 99, 0.2)'
          ],
          borderColor: [
            'rgb(126, 75, 192)',
            'rgb(98, 201, 73)'
          ],
          borderWidth: 1
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            generateLabels: function(chart) {
              return chart.data.datasets.flatMap(function(dataset, datasetIndex) {
                return chart.data.labels.map(function(agentLabel, dataIndex) {
                  return {
                    text: `${dataset.label} - ${agentLabel}`,
                    fillStyle: dataset.backgroundColor[dataIndex],
                    strokeStyle: dataset.borderColor[dataIndex],
                    lineWidth: dataset.borderWidth,
                    datasetIndex: datasetIndex,
                  };
                });
              });
            }
          },
          onClick: function() {}
        }
      },
      scales: {
        y: {
          min: 0,
          max: 6,
          beginAtZero: true,
          ticks: {
            precision: 0
          }
        }
      }
    }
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