#!/usr/bin/env python3
"""
Web UI - Control interface for attack simulation framework
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit
import os
import sys
from pathlib import Path
import yaml
import json
from functools import wraps
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from framework.core.engine import AttackEngine
from framework.core.safety import SafetyValidator
from framework.core.scenario_parser import ScenarioParser

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize components
engine = AttackEngine()
validator = SafetyValidator()
parser = ScenarioParser()

# Store active executions
active_executions = {}


def login_required(f):
    """Decorator for routes requiring authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
@login_required
def index():
    """Main dashboard"""
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Simple authentication (should use proper auth in production)
        config = validator.config
        auth_config = config.get('web_ui', {}).get('auth', {})

        if (username == auth_config.get('username', 'admin') and
            password == auth_config.get('password', 'changeme')):
            session['authenticated'] = True
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid credentials')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('login'))


@app.route('/api/scenarios')
@login_required
def get_scenarios():
    """Get list of available scenarios"""
    try:
        scenarios = parser.list_scenarios()
        return jsonify({'success': True, 'scenarios': scenarios})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/scenario/<path:scenario_file>')
@login_required
def get_scenario_details(scenario_file):
    """Get scenario details"""
    try:
        scenario = parser.load_scenario(scenario_file)
        return jsonify({'success': True, 'scenario': scenario})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/execute', methods=['POST'])
@login_required
def execute_scenario():
    """Execute attack scenario"""
    try:
        data = request.json
        scenario_path = data.get('scenario')
        dry_run = data.get('dry_run', False)

        # Load scenario
        scenario = parser.load_scenario(scenario_path)

        # Safety check
        if not validator.pre_execution_check(scenario):
            return jsonify({
                'success': False,
                'error': 'Safety checks failed'
            })

        if dry_run:
            return jsonify({
                'success': True,
                'message': 'Scenario validated successfully',
                'dry_run': True
            })

        # Execute in background
        execution = engine.orchestrator.execute_scenario(scenario)
        active_executions[execution.execution_id] = execution

        return jsonify({
            'success': True,
            'execution_id': execution.execution_id,
            'message': 'Scenario execution started'
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/execution/<execution_id>')
@login_required
def get_execution_status(execution_id):
    """Get execution status"""
    try:
        execution = active_executions.get(execution_id)
        if not execution:
            return jsonify({'success': False, 'error': 'Execution not found'})

        return jsonify({
            'success': True,
            'execution': execution.to_dict()
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/executions')
@login_required
def list_executions():
    """List all executions"""
    try:
        executions = [
            {
                'execution_id': exec_id,
                'scenario': exec.name,
                'status': exec.status.value,
                'progress': exec.get_progress()
            }
            for exec_id, exec in active_executions.items()
        ]

        return jsonify({'success': True, 'executions': executions})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/attack_path/<execution_id>')
@login_required
def get_attack_path(execution_id):
    """Get attack path visualization data"""
    try:
        execution = active_executions.get(execution_id)
        if not execution:
            return jsonify({'success': False, 'error': 'Execution not found'})

        path = execution.get_attack_path()
        return jsonify({'success': True, 'attack_path': path})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/dashboard')
@login_required
def dashboard():
    """Scenario dashboard"""
    return render_template('dashboard.html')


@app.route('/scenarios')
@login_required
def scenarios():
    """Scenarios page"""
    return render_template('scenarios.html')


@app.route('/monitor')
@login_required
def monitor():
    """Monitoring page"""
    return render_template('monitor.html')


@app.route('/visualization')
@login_required
def visualization():
    """Attack path visualization"""
    return render_template('visualization.html')


# WebSocket events for real-time updates
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    if not session.get('authenticated'):
        return False
    emit('connected', {'message': 'Connected to attack simulation framework'})


@socketio.on('subscribe_execution')
def handle_subscribe(data):
    """Subscribe to execution updates"""
    execution_id = data.get('execution_id')
    # Join room for this execution
    from flask_socketio import join_room
    join_room(execution_id)


def main():
    """Run web server"""
    config = validator.config
    web_config = config.get('web_ui', {})

    host = web_config.get('host', '0.0.0.0')
    port = web_config.get('port', 5000)
    debug = web_config.get('debug', False)

    print(f"""
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║        Attack Simulation Framework - Web Interface           ║
║                                                               ║
║  URL: http://{host}:{port}                                   ║
║                                                               ║
║  ⚠️  FOR AUTHORIZED LAB USE ONLY                              ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    """)

    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


if __name__ == '__main__':
    main()
