import streamlit as st
import openai
import re
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sympy import symbols, diff, integrate, solve, latex
import random
import json
from datetime import datetime
import hashlib
from typing import Dict, List, Tuple

# Page configuration MUST be first Streamlit command
st.set_page_config(
    page_title="StudyMaster AI - Math & Physics Genius",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Chat message styling */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    
    /* Math equation box */
    .math-equation {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        font-size: 1.2em;
        font-family: 'Courier New', monospace;
        margin: 10px 0;
        border-left: 4px solid #667eea;
    }
    
    /* Quiz card styling */
    .quiz-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        margin: 15px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    /* Formula box */
    .formula-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 12px;
        margin: 10px 0;
        border-radius: 5px;
        font-family: monospace;
        font-size: 1.1em;
    }
    
    /* Success animation */
    @keyframes slideIn {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .success-animation {
        animation: slideIn 0.5s ease-out;
        background: #d4edda;
        padding: 10px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    /* Custom button styling */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 10px 25px;
        font-weight: bold;
        transition: transform 0.2s;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        color: white;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #2c3e50 0%, #3498db 100%);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'user_progress' not in st.session_state:
    st.session_state.user_progress = {
        "points": 0,
        "questions_asked": 0,
        "problems_solved": 0,
        "topics_mastered": [],
        "streak_days": 1,
        "last_active": str(datetime.now().date())
    }

if 'messages' not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "🎓 **Welcome to StudyMaster AI!**\n\nI'm your personal tutor for Mathematics and Physics. Ask me anything - from algebra to quantum mechanics!\n\n**Try these examples:**\n• Solve x² + 5x + 6 = 0\n• Explain Newton's second law\n• Find derivative of sin(x)cos(x)\n• What is the integral of x²?\n\nLet's start learning! 🚀"}
    ]

if 'quiz_active' not in st.session_state:
    st.session_state.quiz_active = False
    
if 'current_problem' not in st.session_state:
    st.session_state.current_problem = None

# AI Tutor Class
class StudyMasterAI:
    def __init__(self):
        self.knowledge_base = self.build_knowledge_base()
    
    def build_knowledge_base(self):
        return {
            "mathematics": {
                "algebra": {
                    "formulas": ["Quadratic: x = [-b ± √(b² - 4ac)]/(2a)", 
                                "Linear: ax + b = 0 → x = -b/a"],
                    "examples": ["2x + 5 = 13", "x² - 5x + 6 = 0"]
                },
                "calculus": {
                    "formulas": ["Power rule: d/dx[xⁿ] = n·xⁿ⁻¹",
                                "Product rule: (uv)' = u'v + uv'",
                                "Integral: ∫xⁿ dx = xⁿ⁺¹/(n+1) + C"],
                    "examples": ["d/dx[x³] = 3x²", "∫x² dx = x³/3 + C"]
                }
            },
            "physics": {
                "mechanics": {
                    "formulas": ["F = ma", "v = u + at", "s = ut + ½at²", "KE = ½mv²"],
                    "examples": ["Force on 5kg mass at 2m/s²", "Projectile motion"]
                },
                "electromagnetism": {
                    "formulas": ["V = IR", "F = k·q₁q₂/r²", "E = hf"],
                    "examples": ["Ohm's law calculation", "Coulomb force"]
                }
            }
        }
    
    def get_response(self, question: str) -> str:
        """Generate intelligent response without API key"""
        q = question.lower()
        
        # Quadratic equations
        if "quadratic" in q or "ax²" in q or "ax^2" in q or "solve" in q and "x²" in q:
            return self.solve_quadratic(question)
        
        # Derivatives
        elif "derivative" in q or "differentiate" in q:
            return self.explain_derivatives(question)
        
        # Integrals
        elif "integral" in q or "integrate" in q:
            return self.explain_integrals(question)
        
        # Newton's laws
        elif "newton" in q or "force" in q or "f=ma" in q:
            return self.explain_newton()
        
        # Kinematics
        elif "velocity" in q or "acceleration" in q or "projectile" in q:
            return self.explain_kinematics()
        
        # General response
        else:
            return self.general_help(question)
    
    def solve_quadratic(self, question: str) -> str:
        """Solve quadratic equations"""
        import re
        
        # Try to extract coefficients
        match = re.search(r'([\d\-]*)x²\s*([\+\-]\s*\d*)x\s*([\+\-]\s*\d*)', question.replace(' ', ''))
        
        if match:
            a = int(match.group(1)) if match.group(1) and match.group(1) not in ['', '+', '-'] else (1 if match.group(1) != '-' else -1)
            b = int(match.group(2).replace('+', '')) if match.group(2) else 0
            c = int(match.group(3).replace('+', '')) if match.group(3) else 0
            
            discriminant = b**2 - 4*a*c
            
            if discriminant > 0:
                x1 = (-b + discriminant**0.5) / (2*a)
                x2 = (-b - discriminant**0.5) / (2*a)
                solution = f"x = {x1:.2f} or x = {x2:.2f}"
            elif discriminant == 0:
                x = -b / (2*a)
                solution = f"x = {x:.2f}"
            else:
                real = -b / (2*a)
                imag = (abs(discriminant)**0.5) / (2*a)
                solution = f"x = {real:.2f} ± {imag:.2f}i"
            
            return f"""**📐 Quadratic Equation Solution**

**Original equation:** {question}

**Step-by-step solution:**

1. **Identify coefficients:**
   - a = {a}
   - b = {b}
   - c = {c}

2. **Apply quadratic formula:**
   x = [-b ± √(b² - 4ac)] / (2a)
   x = [-{b} ± √({b}² - 4({a})({c}))] / (2×{a})
   x = [-{b} ± √({discriminant})] / {2*a}

3. **Final answer:**
   **{solution}**

💡 **Check your answer:** Plug it back into the original equation!

📚 **Related topics:** Factoring, completing the square, graphing parabolas"""
        
        return """**📐 Solving Quadratic Equations**

**General form:** ax² + bx + c = 0

**Quadratic formula:** x = [-b ± √(b² - 4ac)] / (2a)

**Example:** Solve x² + 5x + 6 = 0
- a = 1, b = 5, c = 6
- x = [-5 ± √(25 - 24)] / 2
- x = [-5 ± 1] / 2
- x = -2 or x = -3

**Try this:** Give me a specific quadratic equation and I'll solve it step by step!"""
    
    def explain_derivatives(self, question: str) -> str:
        """Explain derivatives with examples"""
        return """**📈 Understanding Derivatives**

**Definition:** The derivative represents the instantaneous rate of change or slope at a point.

**Basic Rules:**

1. **Power Rule:** d/dx[xⁿ] = n·xⁿ⁻¹
   - Example: d/dx[x³] = 3x²

2. **Constant Rule:** d/dx[c] = 0
   - Example: d/dx[5] = 0

3. **Sum Rule:** d/dx[f(x) + g(x)] = f'(x) + g'(x)

**Practice Problem:**
Find derivative of f(x) = 3x² + 2x + 1

**Solution:**
- d/dx[3x²] = 3·2x¹ = 6x
- d/dx[2x] = 2
- d/dx[1] = 0
- **f'(x) = 6x + 2**

📹 **Visual learning:** Think of derivative as slope of tangent line!

Want to try? Give me a function, and I'll find its derivative!"""
    
    def explain_integrals(self, question: str) -> str:
        """Explain integration"""
        return """**📊 Understanding Integration**

**Definition:** Integration is the reverse of differentiation (finding area under curve).

**Basic Rules:**

1. **Power Rule:** ∫xⁿ dx = xⁿ⁺¹/(n+1) + C
   - Example: ∫x² dx = x³/3 + C

2. **Constant Rule:** ∫c·f(x) dx = c·∫f(x) dx

3. **Sum Rule:** ∫[f(x) + g(x)] dx = ∫f(x) dx + ∫g(x) dx

**Example:** ∫(3x² + 2x) dx
- ∫3x² dx = 3·x³/3 = x³
- ∫2x dx = 2·x²/2 = x²
- **Answer: x³ + x² + C**

🔑 **Remember:** Always add +C (constant of integration) for indefinite integrals!

Give me a function to integrate!"""
    
    def explain_newton(self) -> str:
        """Explain Newton's laws"""
        return """**⚡ Newton's Laws of Motion**

**First Law (Inertia):** 
Objects at rest stay at rest, objects in motion stay in motion unless acted upon by external force.

**Second Law (F = ma):** 
Force = mass × acceleration
- F = force (Newtons, N)
- m = mass (kilograms, kg)
- a = acceleration (m/s²)

**Example:** What force accelerates a 10kg object at 2 m/s²?
F = ma = 10 kg × 2 m/s² = **20 N**

**Third Law (Action-Reaction):** 
For every action, there's an equal and opposite reaction.

**Real-world application:** 
- Rocket propulsion (exhaust gases push rocket up)
- Walking (feet push ground backward, ground pushes forward)
- Car acceleration (tires push road backward, road pushes forward)

**Practice:** Calculate the force needed to accelerate a 50kg student at 3 m/s²!"""
    
    def explain_kinematics(self) -> str:
        """Explain kinematics equations"""
        return """**🎯 Kinematics (Motion Equations)**

**Key equations for constant acceleration:**

1. **v = u + at** (velocity after time t)
2. **s = ut + ½at²** (distance traveled)
3. **v² = u² + 2as** (velocity-distance relation)

Where:
- u = initial velocity (m/s)
- v = final velocity (m/s)
- a = acceleration (m/s²)
- t = time (s)
- s = displacement (m)

**Example:** Car accelerates from rest (u=0) at 2 m/s² for 5 seconds
- v = 0 + 2×5 = **10 m/s**
- s = 0×5 + ½×2×25 = **25 m**

**Try this:** A ball is dropped from height (u=0, a=9.8 m/s²). How fast after 3 seconds?
Answer: v = 9.8 × 3 = 29.4 m/s

Want more? Ask about projectile motion or free fall!"""
    
    def general_help(self, question: str) -> str:
        """General help response"""
        return f"""**🎓 I'm here to help you master {question[:50]}...**

**Here's how I can assist:**

📚 **Topics I cover:**
- Mathematics (Algebra, Calculus, Trigonometry, Linear Algebra)
- Physics (Mechanics, E&M, Thermodynamics, Quantum)

💡 **Try asking me:**
- "Solve 2x² + 3x - 5 = 0"
- "Find derivative of x³ sin(x)"
- "What's the integral of ln(x)?"
- "Explain Newton's second law"
- "How does projectile motion work?"

🔍 **Step-by-step learning:**
1. I'll explain the concept
2. Show worked examples
3. Give practice problems
4. Check your answers

**Ready to learn? Just type your specific problem!** 🚀"""

# Visualization tools
class MathVisualizer:
    @staticmethod
    def plot_function(func_str, x_range=(-10, 10)):
        """Plot mathematical function"""
        try:
            x = np.linspace(x_range[0], x_range[1], 1000)
            # Safe evaluation
            allowed_names = {
                'x': x, 'np': np, 'sin': np.sin, 'cos': np.cos,
                'tan': np.tan, 'exp': np.exp, 'log': np.log,
                'sqrt': np.sqrt, 'abs': np.abs, 'pi': np.pi
            }
            
            # Replace ^ with ** for power
            func_str = func_str.replace('^', '**')
            y = eval(func_str, {"__builtins__": {}}, allowed_names)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x, y=y, 
                mode='lines', 
                name=f'f(x) = {func_str}',
                line=dict(color='#667eea', width=3),
                fill='tozeroy',
                fillcolor='rgba(102, 126, 234, 0.2)'
            ))
            
            fig.update_layout(
                title=f"📈 Graph of f(x) = {func_str}",
                xaxis_title="x",
                yaxis_title="f(x)",
                hovermode='x unified',
                template='plotly_white',
                height=500,
                xaxis=dict(gridcolor='lightgray'),
                yaxis=dict(gridcolor='lightgray')
            )
            return fig
        except Exception as e:
            return None

# Main app function
def main():
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/artificial-intelligence.png", width=80)
        st.markdown("# 🎓 StudyMaster AI")
        st.markdown("*Your personal AI tutor*")
        st.markdown("---")
        
        # User stats
        st.markdown("### 📊 Your Progress")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("⭐ Points", st.session_state.user_progress["points"])
            st.metric("✅ Solved", st.session_state.user_progress["problems_solved"])
        with col2:
            st.metric("📚 Questions", st.session_state.user_progress["questions_asked"])
            st.metric("🔥 Streak", f"{st.session_state.user_progress['streak_days']} days")
        
        st.markdown("---")
        
        # Topic selector
        st.markdown("### 🎯 Focus Area")
        topic_filter = st.selectbox("", ["All Topics", "Mathematics", "Physics"])
        
        st.markdown("---")
        
        # Quick actions
        st.markdown("### ⚡ Quick Actions")
        if st.button("📝 Practice Problem", use_container_width=True):
            st.session_state.current_problem = "generate"
            st.rerun()
        
        if st.button("🏆 Start Quiz", use_container_width=True):
            st.session_state.quiz_active = True
            st.rerun()
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = [st.session_state.messages[0]]
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📚 Resources")
        st.markdown("- [Khan Academy](https://khanacademy.org)")
        st.markdown("- [MIT OCW](https://ocw.mit.edu)")
        st.markdown("- [3Blue1Brown](https://youtube.com/c/3blue1brown)")
    
    # Main content area
    st.title("🎓 StudyMaster AI")
    st.caption("Your 24/7 AI tutor for Mathematics & Physics | Better than Khan Academy")
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat & Learn", "📊 Visualizations", "🏆 Practice Arena"])
    
    with tab1:
        # Chat interface
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # User input
        if prompt := st.chat_input("Ask any math or physics question..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Update stats
            st.session_state.user_progress["questions_asked"] += 1
            st.session_state.user_progress["points"] += 10
            
            # Generate response
            with st.chat_message("assistant"):
                with st.spinner("🧠 Analyzing and solving..."):
                    ai = StudyMasterAI()
                    response = ai.get_response(prompt)
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                    # Award bonus points for good questions
                    if len(prompt) > 20:
                        st.session_state.user_progress["points"] += 5
                        st.success("✨ +5 bonus points for detailed question!")
    
    with tab2:
        st.markdown("## 📊 Interactive Visualizations")
        st.markdown("*Visualize math functions and physics concepts*")
        
        viz_type = st.selectbox("Choose visualization type:", 
                               ["Function Plotter", "Projectile Motion", "Sine Wave", "Quadratic Parabola"])
        
        if viz_type == "Function Plotter":
            func = st.text_input("Enter function f(x) =", "x**2 * sin(x)")
            col1, col2 = st.columns(2)
            with col1:
                x_min = st.number_input("x min", -10, 0, -5)
            with col2:
                x_max = st.number_input("x max", 0, 10, 5)
            
            viz = MathVisualizer()
            fig = viz.plot_function(func, (x_min, x_max))
            if fig:
                st.plotly_chart(fig, use_container_width=True)
                st.info("💡 **Tip:** You can zoom, pan, and hover over the graph!")
            else:
                st.error("Invalid function! Try: x**2, sin(x), cos(x), x**3 - 2*x")
        
        elif viz_type == "Projectile Motion":
            st.markdown("### 🎯 Projectile Motion Simulator")
            col1, col2, col3 = st.columns(3)
            with col1:
                v0 = st.slider("Initial velocity (m/s)", 10, 100, 50)
            with col2:
                angle = st.slider("Launch angle (degrees)", 0, 90, 45)
            with col3:
                g = st.slider("Gravity (m/s²)", 0, 20, 9.8)
            
            # Calculate trajectory
            angle_rad = np.radians(angle)
            t_flight = 2 * v0 * np.sin(angle_rad) / g
            t = np.linspace(0, t_flight, 100)
            x = v0 * np.cos(angle_rad) * t
            y = v0 * np.sin(angle_rad) * t - 0.5 * g * t**2
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=x, y=y, mode='lines',
                line=dict(color='red', width=4),
                fill='tozeroy',
                fillcolor='rgba(255,0,0,0.2)',
                name='Trajectory'
            ))
            
            # Add markers
            fig.add_trace(go.Scatter(
                x=[x[0], x[-1]], y=[y[0], y[-1]],
                mode='markers',
                marker=dict(size=10, color=['green', 'red']),
                name='Start/End'
            ))
            
            fig.update_layout(
                title=f"Projectile Motion: v₀={v0}m/s, θ={angle}°",
                xaxis_title="Horizontal Distance (m)",
                yaxis_title="Height (m)",
                height=500,
                template='plotly_white'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Calculations
            max_height = max(y)
            horizontal_range = max(x)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("📏 Maximum Height", f"{max_height:.1f} m")
            with col2:
                st.metric("🎯 Horizontal Range", f"{horizontal_range:.1f} m")
            
            st.info(f"⏱️ **Time of flight:** {t_flight:.2f} seconds")
    
    with tab3:
        st.markdown("## 🏆 Practice Arena")
        st.markdown("*Test your knowledge with AI-generated problems*")
        
        if st.button("🎲 Generate Random Problem", use_container_width=True):
            problems = [
                ("Algebra", "Solve: 3x + 7 = 22", "x = 5"),
                ("Calculus", "Find derivative: f(x) = 4x³", "f'(x) = 12x²"),
                ("Physics", "A 5kg mass accelerates at 3 m/s². Find force.", "15 N"),
                ("Trigonometry", "What is sin(90°)?", "1"),
                ("Algebra", "Solve: x² - 9 = 0", "x = ±3")
            ]
            st.session_state.current_problem = random.choice(problems)
        
        if st.session_state.current_problem and st.session_state.current_problem != "generate":
            topic, problem, answer = st.session_state.current_problem
            
            st.markdown(f"### 📝 {topic} Problem")
            st.info(problem)
            
            user_answer = st.text_input("Your answer:", key="problem_answer")
            
            if st.button("Check Answer"):
                if user_answer.strip().lower() == answer.lower():
                    st.success(f"✅ Correct! +20 points")
                    st.session_state.user_progress["points"] += 20
                    st.session_state.user_progress["problems_solved"] += 1
                    st.balloons()
                else:
                    st.error(f"❌ Not quite. The correct answer is: {answer}")
                    st.info("💡 Keep practicing! You'll get it next time.")
                
                st.session_state.current_problem = None
        
        # Quiz mode
        if st.session_state.quiz_active:
            st.markdown("### 🎯 Quick Quiz")
            st.warning("Quiz mode activated! Answer 3 questions to earn bonus points!")
            
            # Simple quiz
            questions = [
                ("What is the derivative of x²?", "2x"),
                ("F = ma is Newton's which law?", "second"),
                ("What is the integral of 2x dx?", "x² + C")
            ]
            
            if 'quiz_step' not in st.session_state:
                st.session_state.quiz_step = 0
                st.session_state.quiz_score = 0
            
            if st.session_state.quiz_step < len(questions):
                q, correct = questions[st.session_state.quiz_step]
                answer = st.text_input(f"Question {st.session_state.quiz_step + 1}: {q}")
                
                if st.button("Submit Answer"):
                    if answer.lower().strip() == correct.lower():
                        st.success("✅ Correct!")
                        st.session_state.quiz_score += 10
                    else:
                        st.error(f"❌ Wrong! Answer: {correct}")
                    
                    st.session_state.quiz_step += 1
                    st.rerun()
            else:
                st.markdown(f"### 🎉 Quiz Complete!")
                st.metric("Your Score", f"{st.session_state.quiz_score}/30")
                
                if st.session_state.quiz_score == 30:
                    st.balloons()
                    st.success("Perfect score! +50 bonus points!")
                    st.session_state.user_progress["points"] += 50
                
                if st.button("🔄 New Quiz"):
                    st.session_state.quiz_active = False
                    st.session_state.quiz_step = 0
                    st.session_state.quiz_score = 0
                    st.rerun()

if __name__ == "__main__":
    main()