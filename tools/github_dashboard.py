#!/usr/bin/env python3
"""
GitHub Pages Dashboard Generator
生成靜態 HTML 儀表板，用於在手機上查看狀態
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path

# 配置
DATA_DIR = Path("data")
OUTPUT_FILE = Path("index.html")


def load_json(filename):
    """載入 JSON 檔案"""
    filepath = DATA_DIR / filename
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def load_markdown(filename):
    """載入 Markdown 檔案並解析為結構化數據"""
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return None
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    return content


def parse_heartbeat(content):
    """解析 HEARTBEAT.md 內容"""
    if not content:
        return {"high": [], "today": [], "week": [], "background": []}
    
    sections = {
        "high": [],
        "today": [],
        "week": [],
        "background": []
    }
    
    current_section = None
    for line in content.split("\n"):
        line = line.strip()
        if "⚠️ 高優先級" in line or "緊急事項" in line:
            current_section = "high"
        elif "📋 今日關注" in line or "高優先級" in line:
            current_section = "today"
        elif "📌 本週追蹤" in line:
            current_section = "week"
        elif "💡 背景關注" in line:
            current_section = "background"
        elif line.startswith("- [") and current_section:
            # 提取任務內容
            match = re.search(r'- \[([ x])\] (.+)', line)
            if match:
                checked = match.group(1) == "x"
                text = match.group(2)
                sections[current_section].append({
                    "text": text,
                    "done": checked
                })
    
    return sections


def parse_memory(content):
    """解析 MEMORY.md 內容"""
    if not content:
        return {"events": [], "decisions": [], "learnings": [], "preferences": [], "projects": []}
    
    sections = {
        "events": [],
        "decisions": [],
        "learnings": [],
        "preferences": [],
        "projects": []
    }
    
    current_section = None
    for line in content.split("\n"):
        line = line.strip()
        if "## 重要事件" in line:
            current_section = "events"
        elif "## 關鍵決定" in line:
            current_section = "decisions"
        elif "## 學習與見解" in line or "## 學習" in line:
            current_section = "learnings"
        elif "## 用戶偏好" in line:
            current_section = "preferences"
        elif "## 專案狀態" in line:
            current_section = "projects"
        elif line.startswith("- [") and current_section:
            match = re.search(r'- \[([\d-]+)\] (.+)', line)
            if match:
                date = match.group(1)
                text = match.group(2)
                sections[current_section].append({
                    "date": date,
                    "text": text
                })
    
    return sections


def generate_html(working_memory, heartbeat, memory):
    """生成 HTML 儀表板"""
    
    # 解析數據
    heartbeat_data = parse_heartbeat(heartbeat)
    memory_data = parse_memory(memory)
    
    # 統計數據
    total_tasks = working_memory.get("metadata", {}).get("total_items", 0) if working_memory else 0
    pending_tasks = working_memory.get("metadata", {}).get("pending_count", 0) if working_memory else 0
    completed_tasks = working_memory.get("metadata", {}).get("completed_count", 0) if working_memory else 0
    
    # 生成任務 HTML
    tasks_html = ""
    if working_memory and working_memory.get("items"):
        for item in working_memory["items"]:
            priority_class = f"priority-{item.get('priority', 'medium')}"
            tags_html = "".join([f'<span class="tag">{tag}</span>' for tag in item.get("tags", [])])
            status_class = "done" if item.get("status") == "completed" else "pending"
            status_icon = "✓" if item.get("status") == "completed" else "○"
            
            tasks_html += f'''
            <div class="task-card {priority_class}">
                <div class="task-header">
                    <span class="status-icon {status_class}">{status_icon}</span>
                    <span class="task-content">{item.get("content", "")}</span>
                </div>
                <div class="task-meta">
                    {tags_html}
                    <span class="priority-badge {item.get('priority', 'medium')}">{item.get('priority', 'medium')}</span>
                </div>
            </div>
            '''
    else:
        tasks_html = '<div class="empty-state">暫無待辦事項</div>'
    
    # 生成心跳任務 HTML
    def generate_checklist(items, empty_msg):
        if not items:
            return f'<div class="empty-state">{empty_msg}</div>'
        html = '<div class="checklist">'
        for item in items:
            checked_class = "checked" if item.get("done") else ""
            html += f'<div class="check-item {checked_class}"><span class="check-box"></span>{item.get("text", "")}</div>'
        html += '</div>'
        return html
    
    high_priority_html = generate_checklist(heartbeat_data["high"], "無高優先級事項")
    today_html = generate_checklist(heartbeat_data["today"], "無今日關注事項")
    week_html = generate_checklist(heartbeat_data["week"], "無本週追蹤事項")
    
    # 生成記憶 HTML
    def generate_memory_list(items, empty_msg):
        if not items:
            return f'<div class="empty-state">{empty_msg}</div>'
        html = '<div class="memory-list">'
        for item in items:
            html += f'<div class="memory-item"><span class="memory-date">{item.get("date", "")}</span>{item.get("text", "")}</div>'
        html += '</div>'
        return html
    
    events_html = generate_memory_list(memory_data["events"][-5:], "無重要事件")
    projects_html = generate_memory_list(memory_data["projects"], "無專案狀態")
    
    # 生成 HTML
    html = f'''<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta http-equiv="refresh" content="300">
    <title>我的狀態儀表板</title>
    <style>
        :root {{
            --bg-primary: #0f0f23;
            --bg-secondary: #1a1a2e;
            --bg-card: #16213e;
            --text-primary: #eaeaea;
            --text-secondary: #a0a0a0;
            --accent-primary: #00d4ff;
            --accent-secondary: #7b2cbf;
            --success: #00d9a3;
            --warning: #ffb800;
            --danger: #ff4757;
            --border: rgba(255,255,255,0.1);
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 100%;
            padding: 16px;
        }}
        
        header {{
            text-align: center;
            padding: 20px 0;
            border-bottom: 1px solid var(--border);
            margin-bottom: 20px;
        }}
        
        h1 {{
            font-size: 1.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        .last-updated {{
            font-size: 0.75rem;
            color: var(--text-secondary);
            margin-top: 8px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            margin-bottom: 24px;
        }}
        
        .stat-card {{
            background: var(--bg-card);
            border-radius: 12px;
            padding: 16px 8px;
            text-align: center;
            border: 1px solid var(--border);
        }}
        
        .stat-number {{
            font-size: 1.75rem;
            font-weight: 700;
            color: var(--accent-primary);
        }}
        
        .stat-label {{
            font-size: 0.75rem;
            color: var(--text-secondary);
            margin-top: 4px;
        }}
        
        .section {{
            background: var(--bg-card);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 16px;
            border: 1px solid var(--border);
        }}
        
        .section-title {{
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        
        .section-icon {{
            font-size: 1.2rem;
        }}
        
        .task-card {{
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            padding: 14px;
            margin-bottom: 10px;
            border-left: 3px solid var(--accent-primary);
        }}
        
        .task-card.priority-high {{ border-left-color: var(--danger); }}
        .task-card.priority-medium {{ border-left-color: var(--warning); }}
        .task-card.priority-low {{ border-left-color: var(--success); }}
        
        .task-header {{
            display: flex;
            align-items: flex-start;
            gap: 10px;
        }}
        
        .status-icon {{
            font-size: 1.1rem;
            flex-shrink: 0;
            margin-top: 2px;
        }}
        
        .status-icon.done {{ color: var(--success); }}
        .status-icon.pending {{ color: var(--text-secondary); }}
        
        .task-content {{
            font-size: 0.95rem;
            line-height: 1.5;
        }}
        
        .task-meta {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-top: 10px;
            padding-left: 26px;
        }}
        
        .tag {{
            font-size: 0.7rem;
            padding: 3px 8px;
            background: rgba(0,212,255,0.15);
            color: var(--accent-primary);
            border-radius: 20px;
        }}
        
        .priority-badge {{
            font-size: 0.7rem;
            padding: 3px 8px;
            border-radius: 20px;
            text-transform: uppercase;
        }}
        
        .priority-badge.high {{ background: rgba(255,71,87,0.2); color: var(--danger); }}
        .priority-badge.medium {{ background: rgba(255,184,0,0.2); color: var(--warning); }}
        .priority-badge.low {{ background: rgba(0,217,163,0.2); color: var(--success); }}
        
        .checklist {{
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}
        
        .check-item {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 12px;
            background: rgba(255,255,255,0.03);
            border-radius: 10px;
            font-size: 0.9rem;
        }}
        
        .check-item.checked {{
            opacity: 0.6;
            text-decoration: line-through;
        }}
        
        .check-box {{
            width: 18px;
            height: 18px;
            border: 2px solid var(--text-secondary);
            border-radius: 4px;
            flex-shrink: 0;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        
        .check-item.checked .check-box::after {{
            content: "✓";
            color: var(--success);
            font-size: 0.75rem;
        }}
        
        .memory-list {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        
        .memory-item {{
            padding: 12px;
            background: rgba(255,255,255,0.03);
            border-radius: 10px;
            font-size: 0.9rem;
        }}
        
        .memory-date {{
            display: inline-block;
            font-size: 0.7rem;
            padding: 2px 8px;
            background: var(--accent-secondary);
            color: white;
            border-radius: 20px;
            margin-right: 8px;
            margin-bottom: 4px;
        }}
        
        .empty-state {{
            text-align: center;
            padding: 30px 20px;
            color: var(--text-secondary);
            font-size: 0.9rem;
        }}
        
        .priority-section {{
            margin-bottom: 16px;
        }}
        
        .priority-section:last-child {{
            margin-bottom: 0;
        }}
        
        .priority-title {{
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 10px;
            color: var(--text-secondary);
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        
        footer {{
            text-align: center;
            padding: 20px;
            color: var(--text-secondary);
            font-size: 0.75rem;
        }}
        
        .refresh-hint {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 8px 16px;
            background: rgba(0,212,255,0.1);
            border-radius: 20px;
        }}
        
        @media (min-width: 768px) {{
            .container {{
                max-width: 600px;
                margin: 0 auto;
            }}
        }}
        
        /* 動畫 */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        .section {{
            animation: fadeIn 0.3s ease-out;
        }}
        
        .section:nth-child(2) {{ animation-delay: 0.05s; }}
        .section:nth-child(3) {{ animation-delay: 0.1s; }}
        .section:nth-child(4) {{ animation-delay: 0.15s; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 我的狀態儀表板</h1>
            <div class="last-updated">最後更新：{datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
        </header>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{total_tasks}</div>
                <div class="stat-label">總任務</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{pending_tasks}</div>
                <div class="stat-label">待處理</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{completed_tasks}</div>
                <div class="stat-label">已完成</div>
            </div>
        </div>
        
        <div class="section">
            <h2 class="section-title"><span class="section-icon">📝</span> 待辦事項</h2>
            {tasks_html}
        </div>
        
        <div class="section">
            <h2 class="section-title"><span class="section-icon">⚡</span> 心跳檢查</h2>
            
            <div class="priority-section">
                <div class="priority-title">🔴 高優先級</div>
                {high_priority_html}
            </div>
            
            <div class="priority-section">
                <div class="priority-title">📋 今日關注</div>
                {today_html}
            </div>
            
            <div class="priority-section">
                <div class="priority-title">📌 本週追蹤</div>
                {week_html}
            </div>
        </div>
        
        <div class="section">
            <h2 class="section-title"><span class="section-icon">🧠</span> 近期重要事件</h2>
            {events_html}
        </div>
        
        <div class="section">
            <h2 class="section-title"><span class="section-icon">📁</span> 專案狀態</h2>
            {projects_html}
        </div>
        
        <footer>
            <div class="refresh-hint">
                <span>🔄</span>
                <span>每 5 分鐘自動刷新</span>
            </div>
        </footer>
    </div>
    
    <script>
        // 自動刷新（每 5 分鐘）
        setTimeout(function() {{
            location.reload();
        }}, 5 * 60 * 1000);
        
        // 顯示最後更新時間
        console.log('Dashboard loaded at:', new Date().toLocaleString('zh-TW'));
    </script>
</body>
</html>'''
    
    return html


def main():
    """主函數"""
    print("🚀 生成 GitHub Pages 儀表板...")
    
    # 確保數據目錄存在
    DATA_DIR.mkdir(exist_ok=True)
    
    # 載入數據
    working_memory = load_json("working_memory.json")
    topics = load_json("topics.json")
    heartbeat = load_markdown("HEARTBEAT.md")
    memory = load_markdown("MEMORY.md")
    
    # 生成 HTML
    html = generate_html(working_memory, heartbeat, memory)
    
    # 寫入文件
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"✅ 儀表板已生成：{OUTPUT_FILE}")
    print(f"📊 數據來源：")
    print(f"   - working_memory.json: {'✓' if working_memory else '✗'}")
    print(f"   - topics.json: {'✓' if topics else '✗'}")
    print(f"   - HEARTBEAT.md: {'✓' if heartbeat else '✗'}")
    print(f"   - MEMORY.md: {'✓' if memory else '✗'}")


if __name__ == "__main__":
    main()
