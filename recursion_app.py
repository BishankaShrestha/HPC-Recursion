"""
Serial vs Parallel Recursion Performance Demo
A Streamlit app demonstrating true parallel execution with multiprocessing
"""

import streamlit as st
import time
import pandas as pd
import plotly.graph_objects as go
import numpy as np
import platform

# Import multiprocessing with platform-specific handling
import multiprocessing as mp
from multiprocessing import Pool, cpu_count

# Fix multiprocessing on macOS
#spawn method is very safe method recommended by python to create new processes.
if platform.system() == 'Darwin':
    try:
        mp.set_start_method('spawn', force=True)
    except RuntimeError:
        # Start method already set, ignore
        pass

# Set page config
st.set_page_config(
    page_title="Serial vs Parallel Recursion",
    page_icon="🚀",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<p class="main-header">🚀 Serial vs Parallel Recursion</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Real multiprocessing performance comparison using Fibonacci calculation</p>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("⚙️ Configuration")
st.sidebar.markdown(f"**CPU Cores Available:** {cpu_count()}")
st.sidebar.markdown("---")

# Input parameters
test_range = st.sidebar.slider(
    "Test Range (Fibonacci n values)",
    min_value=20,
    max_value=45,
    value=(30, 38),
    step=1,
    help="⚠️ Higher values take exponentially longer but show better parallel benefits"
)

step_size = st.sidebar.selectbox(
    "Step Size",
    options=[1, 2, 3],
    index=1,
    help="Increment between test values"
)

num_processes = st.sidebar.slider(
    "Number of Parallel Processes",
    min_value=2,
    max_value=cpu_count(),
    value=min(4, cpu_count()),
    help="Number of processes for parallel execution"
)

st.sidebar.markdown("---")
st.sidebar.info("""
**How it works:**
- **Serial**: One process calculates everything sequentially
- **Parallel**: Multiple processes split the work using Python's multiprocessing

**💡 Tip:** For inputs n < 28, parallel overhead
makes it slower. Test with n ≥ 30 to see real benefits!
""")


# ==================== FIBONACCI FUNCTIONS ====================

def fibonacci_serial(n):
    """Serial Fibonacci calculation - recursive"""
    if n <= 1:
        return n
    return fibonacci_serial(n - 1) + fibonacci_serial(n - 2)


def fibonacci_helper(n):
    """Helper function for parallel execution"""
    if n <= 1:
        return n
    return fibonacci_serial(n - 1) + fibonacci_serial(n - 2)


def fibonacci_parallel(n, num_proc=4):
    """
    Parallel Fibonacci using multiprocessing
    Splits the two main branches across separate processes
    """
    if n <= 1:
        return n
    
    # For small n, overhead isn't worth it
    # Threshold adjusted: parallel benefits show up around n=28+
    if n < 28:
        return fibonacci_serial(n)
    
    # Split into two main branches and compute in parallel
    try:
        with Pool(processes=num_proc) as pool:
            results = pool.map(fibonacci_serial, [n-1, n-2])
        return results[0] + results[1]
    except Exception as e:
        # Fallback to serial on error
        st.warning(f"Parallel execution failed, using serial fallback: {e}")
        return fibonacci_serial(n)


def benchmark_serial(test_values):
    """Run serial benchmark"""
    results = []
    for n in test_values:
        start = time.perf_counter()
        fibonacci_serial(n)
        end = time.perf_counter()
        elapsed = (end - start) * 1000  # Convert to milliseconds
        results.append({'n': n, 'time': elapsed})
    return results


def benchmark_parallel(test_values, num_proc):
    """Run parallel benchmark"""
    results = []
    for n in test_values:
        start = time.perf_counter()
        fibonacci_parallel(n, num_proc)
        end = time.perf_counter()
        elapsed = (end - start) * 1000  # Convert to milliseconds
        results.append({'n': n, 'time': elapsed})
    return results


# ==================== MAIN APP ====================

# Run benchmark button
if st.button("▶️ Run Benchmark", type="primary", use_container_width=True):
    # Generate test values
    test_values = list(range(test_range[0], test_range[1] + 1, step_size))
    
    st.markdown("---")
    st.subheader("📊 Running Benchmark...")
    
    # Progress bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Initialize results storage
    serial_results = []
    parallel_results = []
    
    # Run benchmarks
    total_tests = len(test_values)
    
    for idx, n in enumerate(test_values):
        # Update progress
        progress = (idx + 1) / total_tests
        progress_bar.progress(progress)
        status_text.text(f"Testing Fibonacci({n})... ({idx + 1}/{total_tests})")
        
        # Serial benchmark
        start = time.perf_counter()
        fibonacci_serial(n)
        serial_time = (time.perf_counter() - start) * 1000
        serial_results.append(serial_time)
        
        # Parallel benchmark
        start = time.perf_counter()
        fibonacci_parallel(n, num_processes)
        parallel_time = (time.perf_counter() - start) * 1000
        parallel_results.append(parallel_time)
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
    # Calculate speedup
    speedup = [s/p for s, p in zip(serial_results, parallel_results)]
    avg_speedup = np.mean(speedup)
    
    # Success message
    st.success(f"✅ Benchmark Complete! Average Speedup: **{avg_speedup:.2f}x**")
    
    # ==================== METRICS ====================
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="⏱️ Avg Serial Time",
            value=f"{np.mean(serial_results):.2f} ms"
        )
    
    with col2:
        st.metric(
            label="⚡ Avg Parallel Time",
            value=f"{np.mean(parallel_results):.2f} ms"
        )
    
    with col3:
        st.metric(
            label="🚀 Average Speedup",
            value=f"{avg_speedup:.2f}x",
            delta=f"{(avg_speedup - 1) * 100:.1f}% faster"
        )
    
    # ==================== CHART ====================
    st.markdown("---")
    st.subheader("📈 Performance Comparison")
    
    fig = go.Figure()
    
    # Serial line
    fig.add_trace(go.Scatter(
        x=test_values,
        y=serial_results,
        mode='lines+markers',
        name='Serial',
        line=dict(color='#ef4444', width=3),
        marker=dict(size=8)
    ))
    
    # Parallel line
    fig.add_trace(go.Scatter(
        x=test_values,
        y=parallel_results,
        mode='lines+markers',
        name='Parallel',
        line=dict(color='#10b981', width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title="Execution Time vs Input Size",
        xaxis_title="Input Size (n)",
        yaxis_title="Time (milliseconds)",
        hovermode='x unified',
        height=500,
        template='plotly_white'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ==================== SPEEDUP CHART ====================
    st.subheader("⚡ Speedup Factor")
    
    fig2 = go.Figure()
    
    fig2.add_trace(go.Scatter(
        x=test_values,
        y=speedup,
        mode='lines+markers',
        name='Speedup',
        line=dict(color='#3b82f6', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        fillcolor='rgba(59, 130, 246, 0.2)'
    ))
    
    # Add baseline at 1x
    fig2.add_hline(y=1, line_dash="dash", line_color="gray", 
                   annotation_text="No speedup (1x)")
    
    fig2.update_layout(
        title="Parallel Speedup vs Input Size",
        xaxis_title="Input Size (n)",
        yaxis_title="Speedup Factor (x times faster)",
        hovermode='x unified',
        height=400,
        template='plotly_white'
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    
    # ==================== RESULTS TABLE ====================
    st.markdown("---")
    st.subheader("📋 Detailed Results")
    
    # Create DataFrame
    df = pd.DataFrame({
        'Input (n)': test_values,
        'Serial (ms)': [f"{x:.2f}" for x in serial_results],
        'Parallel (ms)': [f"{x:.2f}" for x in parallel_results],
        'Speedup': [f"{x:.2f}x" for x in speedup]
    })
    
    # Display table
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv,
        file_name="recursion_benchmark_results.csv",
        mime="text/csv"
    )

# ==================== CODE EXAMPLES ====================
st.markdown("---")
st.subheader("💻 Code Implementation")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**🔴 Serial Implementation**")
    st.code("""
def fibonacci_serial(n):
    '''Single process, sequential'''
    if n <= 1:
        return n
    return fibonacci_serial(n - 1) + \\
           fibonacci_serial(n - 2)

# All work done by one process
# Time = T(n-1) + T(n-2)
    """, language="python")

with col2:
    st.markdown("**🟢 Parallel Implementation**")
    st.code("""
def fibonacci_parallel(n, num_proc=4):
    '''Multiple processes, concurrent'''
    if n <= 1:
        return n
    if n < 25:
        return fibonacci_serial(n)
    
    # Split work across processes
    with Pool(processes=num_proc) as pool:
        results = pool.map(
            fibonacci_serial, [n-1, n-2]
        )
    
    return results[0] + results[1]

# Work split across CPU cores
# Time ≈ max(T(n-1), T(n-2))
    """, language="python")

# ==================== INFO SECTION ====================
st.markdown("---")
st.info("""
### 🎯 Key Takeaways

**Serial Execution:**
- ✅ Simple, no overhead
- ❌ Uses only one CPU core
- ❌ Time grows exponentially with input size

**Parallel Execution:**
- ✅ Uses multiple CPU cores simultaneously
- ✅ Real parallel computation
- ✅ Significant speedup for large inputs (n ≥ 30)
- ⚠️ Has overhead for small inputs (slower for n < 28)

**Why Parallel Can Be Slower for Small Inputs:**
Creating processes, sharing data, and synchronizing have overhead. For small calculations, this overhead exceeds the benefits. That's why you see parallel being slower for n = 32!

**When Parallel Shines:**
For larger inputs (n ≥ 30), the computation time dominates the overhead, and you'll see 1.5x - 2x speedup as multiple CPU cores work simultaneously. Try with n values 35+ for dramatic differences!
""")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Built with Streamlit | Python Multiprocessing | Real CPU Parallelism</p>
</div>
""", unsafe_allow_html=True)