"""
HTML report generator for data quality and normalization analysis.
"""

from typing import Dict, Any
from jinja2 import Template


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Quality Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .subtitle {
            font-size: 1.2em;
            opacity: 0.9;
        }
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .card h2 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        .score {
            font-size: 3em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }
        .score.good { color: #28a745; }
        .score.medium { color: #ffc107; }
        .score.poor { color: #dc3545; }
        .section {
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f8f9fa;
            font-weight: 600;
            color: #667eea;
        }
        tr:hover {
            background: #f8f9fa;
        }
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: 600;
        }
        .badge.success {
            background: #d4edda;
            color: #155724;
        }
        .badge.warning {
            background: #fff3cd;
            color: #856404;
        }
        .badge.danger {
            background: #f8d7da;
            color: #721c24;
        }
        .violation {
            background: #fff3cd;
            padding: 15px;
            border-left: 4px solid #ffc107;
            margin: 10px 0;
            border-radius: 4px;
        }
        .suggestion {
            background: #d1ecf1;
            padding: 15px;
            border-left: 4px solid #17a2b8;
            margin: 10px 0;
            border-radius: 4px;
        }
        .chart-container {
            position: relative;
            height: 300px;
            margin: 20px 0;
        }
        .progress-bar {
            width: 100%;
            height: 30px;
            background: #e9ecef;
            border-radius: 15px;
            overflow: hidden;
            margin: 10px 0;
        }
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            transition: width 0.3s ease;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 Data Quality Report</h1>
            <div class="subtitle">Database: {{ quality_results.database }}</div>
            <div class="subtitle">Generated: {{ timestamp }}</div>
        </header>

        <div class="summary">
            <div class="card">
                <h2>Overall Quality Score</h2>
                <div class="score {{ quality_class }}">{{ quality_results.quality_score }}%</div>
                <p>Based on validity, completeness, and uniqueness metrics</p>
            </div>
            <div class="card">
                <h2>Normalization Score</h2>
                <div class="score {{ norm_class }}">{{ norm_results.overall_score }}%</div>
                <p>1NF, 2NF, and 3NF compliance</p>
            </div>
            <div class="card">
                <h2>Tables Analyzed</h2>
                <div class="score">{{ quality_results.checked_tables }}</div>
                <p>Out of {{ quality_results.total_tables }} total tables</p>
            </div>
        </div>

        <div class="section">
            <h2>Quality Score Breakdown</h2>
            <div class="chart-container">
                <canvas id="qualityChart"></canvas>
            </div>
        </div>

        {% for table in quality_results.tables %}
        <div class="section">
            <h2>Table: {{ table.table }}</h2>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {{ table.quality_score }}%">
                    {{ table.quality_score }}%
                </div>
            </div>
            <p><strong>Quality Score:</strong> {{ table.quality_score }}%</p>
            <p><strong>Columns Checked:</strong> {{ table.checked_columns }} / {{ table.total_columns }}</p>
            
            <table>
                <thead>
                    <tr>
                        <th>Column</th>
                        <th>Validity</th>
                        <th>Completeness</th>
                        <th>Uniqueness</th>
                        <th>Quality Score</th>
                        <th>Rule Type</th>
                    </tr>
                </thead>
                <tbody>
                    {% for column in table.columns %}
                    <tr>
                        <td><strong>{{ column.column }}</strong></td>
                        <td>{{ "%.2f"|format(column.validity * 100) }}%</td>
                        <td>{{ "%.2f"|format(column.completeness * 100) }}%</td>
                        <td>{{ "%.2f"|format(column.uniqueness * 100) }}%</td>
                        <td>
                            <span class="badge {% if column.quality_score >= 0.8 %}success{% elif column.quality_score >= 0.5 %}warning{% else %}danger{% endif %}">
                                {{ "%.2f"|format(column.quality_score * 100) }}%
                            </span>
                        </td>
                        <td>{{ column.rule_type }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endfor %}

        <div class="section">
            <h2>Normalization Analysis</h2>
            <div class="chart-container">
                <canvas id="normalizationChart"></canvas>
            </div>
        </div>

        {% for table in norm_results.tables %}
        <div class="section">
            <h2>Table: {{ table.table }} - Normalization</h2>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {{ table.overall_score }}%">
                    {{ table.overall_score }}%
                </div>
            </div>
            
            <h3 style="margin-top: 20px; color: #667eea;">1NF Analysis</h3>
            <p><strong>Score:</strong> {{ table['1NF'].score }}%</p>
            <span class="badge {% if table['1NF'].compliant %}success{% else %}danger{% endif %}">
                {% if table['1NF'].compliant %}Compliant{% else %}Non-Compliant{% endif %}
            </span>
            
            {% if table['1NF'].violations %}
            <h4 style="margin-top: 15px;">Violations:</h4>
            {% for violation in table['1NF'].violations %}
            <div class="violation">
                <strong>{{ violation.type }}</strong>: {{ violation.description }}
                {% if violation.column %}<br>Column: {{ violation.column }}{% endif %}
                {% if violation.example %}<br>Example: {{ violation.example }}{% endif %}
            </div>
            {% endfor %}
            {% endif %}

            <h3 style="margin-top: 20px; color: #667eea;">2NF Analysis</h3>
            <p><strong>Score:</strong> {{ table['2NF'].score }}%</p>
            <span class="badge {% if table['2NF'].compliant %}success{% else %}danger{% endif %}">
                {% if table['2NF'].compliant %}Compliant{% else %}Non-Compliant{% endif %}
            </span>
            {% if table['2NF'].note %}<p><em>{{ table['2NF'].note }}</em></p>{% endif %}
            
            {% if table['2NF'].violations %}
            <h4 style="margin-top: 15px;">Violations:</h4>
            {% for violation in table['2NF'].violations %}
            <div class="violation">
                <strong>{{ violation.type }}</strong>: {{ violation.description }}
                {% if violation.primary_key %}<br>Primary Key: {{ violation.primary_key }}{% endif %}
                {% if violation.dependent_column %}<br>Dependent Column: {{ violation.dependent_column }}{% endif %}
            </div>
            {% endfor %}
            {% endif %}

            <h3 style="margin-top: 20px; color: #667eea;">3NF Analysis</h3>
            <p><strong>Score:</strong> {{ table['3NF'].score }}%</p>
            <span class="badge {% if table['3NF'].compliant %}success{% else %}danger{% endif %}">
                {% if table['3NF'].compliant %}Compliant{% else %}Non-Compliant{% endif %}
            </span>
            
            {% if table['3NF'].violations %}
            <h4 style="margin-top: 15px;">Violations:</h4>
            {% for violation in table['3NF'].violations %}
            <div class="violation">
                <strong>{{ violation.type }}</strong>: {{ violation.description }}
                {% if violation.intermediate_column %}<br>Intermediate Column: {{ violation.intermediate_column }}{% endif %}
                {% if violation.dependent_column %}<br>Dependent Column: {{ violation.dependent_column }}{% endif %}
            </div>
            {% endfor %}
            {% endif %}

            {% if table.all_suggestions %}
            <h3 style="margin-top: 20px; color: #667eea;">Suggestions for Improvement</h3>
            {% for suggestion in table.all_suggestions %}
            <div class="suggestion">
                <strong>{{ suggestion.type }}:</strong> {{ suggestion.suggestion }}
                {% if suggestion.column %}<br>Column: {{ suggestion.column }}{% endif %}
            </div>
            {% endfor %}
            {% endif %}
        </div>
        {% endfor %}
    </div>

    <script>
        // Quality Score Chart
        const qualityCtx = document.getElementById('qualityChart').getContext('2d');
        new Chart(qualityCtx, {
            type: 'bar',
            data: {
                labels: [{% for table in quality_results.tables %}'{{ table.table }}'{% if not loop.last %},{% endif %}{% endfor %}],
                datasets: [{
                    label: 'Quality Score (%)',
                    data: [{% for table in quality_results.tables %}{{ table.quality_score * 100 }}{% if not loop.last %},{% endif %}{% endfor %}],
                    backgroundColor: 'rgba(102, 126, 234, 0.6)',
                    borderColor: 'rgba(102, 126, 234, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });

        // Normalization Chart
        const normCtx = document.getElementById('normalizationChart').getContext('2d');
        new Chart(normCtx, {
            type: 'radar',
            data: {
                labels: [{% for table in norm_results.tables %}'{{ table.table }}'{% if not loop.last %},{% endif %}{% endfor %}],
                datasets: [{
                    label: '1NF',
                    data: [{% for table in norm_results.tables %}{{ table['1NF'].score }}{% if not loop.last %},{% endif %}{% endfor %}],
                    backgroundColor: 'rgba(102, 126, 234, 0.2)',
                    borderColor: 'rgba(102, 126, 234, 1)',
                    borderWidth: 2
                }, {
                    label: '2NF',
                    data: [{% for table in norm_results.tables %}{{ table['2NF'].score }}{% if not loop.last %},{% endif %}{% endfor %}],
                    backgroundColor: 'rgba(118, 75, 162, 0.2)',
                    borderColor: 'rgba(118, 75, 162, 1)',
                    borderWidth: 2
                }, {
                    label: '3NF',
                    data: [{% for table in norm_results.tables %}{{ table['3NF'].score }}{% if not loop.last %},{% endif %}{% endfor %}],
                    backgroundColor: 'rgba(255, 193, 7, 0.2)',
                    borderColor: 'rgba(255, 193, 7, 1)',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    </script>
</body>
</html>
"""


def get_score_class(score: float) -> str:
    """Get CSS class for score color."""
    if score >= 80:
        return "good"
    elif score >= 50:
        return "medium"
    else:
        return "poor"


def generate_report(
    quality_results: Dict[str, Any],
    norm_results: Dict[str, Any],
    output_path: str
):
    """
    Generate HTML report from quality and normalization results.
    
    Args:
        quality_results: Results from quality_checker
        norm_results: Results from normalization_analyzer
        output_path: Path to save HTML report
    """
    from datetime import datetime
    
    template = Template(HTML_TEMPLATE)
    
    # Prepare data for template
    quality_class = get_score_class(quality_results['quality_score'] * 100)
    norm_class = get_score_class(norm_results['overall_score'])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html_content = template.render(
        quality_results=quality_results,
        norm_results=norm_results,
        quality_class=quality_class,
        norm_class=norm_class,
        timestamp=timestamp
    )
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Report generated successfully at {output_path}")
