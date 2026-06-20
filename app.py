import streamlit as st
import openai
import json

# --- CONFIGURATION ---
# Replace with your actual DeepSeek API Key
DEEPSEEK_API_KEY = "sk-91565e3e252f44dfaba2b80eac27274d"
client = openai.OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

st.set_page_config(page_title="民宿营销助手", page_icon="🏠")

# --- BACKEND LOGIC ---
def generate_xhs_content(user_data):
    system_prompt = """
    You are an expert Xiaohongshu strategist. Output ONLY valid JSON.
    Structure: { "days": { "day1": {"title": "...", "body": "...", "hashtags": "..."}, ... } }
    Follow the 7-day narrative arc: Hook, Experience, Story, Audience, Journey, Secret, Conversion.
    Use Xiaohongshu style: Emojis, line breaks, authentic tone.
    """
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generate content for: {json.dumps(user_data)}"}
        ],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

# --- UI STATE MANAGEMENT ---
if 'current_step' not in st.session_state:
    st.session_state.current_step = 'input'
if 'data' not in st.session_state:
    st.session_state.data = None

# --- UI: INPUT MODULE ---
if st.session_state.current_step == 'input':
    st.title("🏠 民宿营销助手")
    st.subheader("3 分钟生成 7 天爆款笔记")
    
    with st.form("marketing_form"):
        audience = st.radio("你的客人最喜欢谁？", ["情侣/浪漫", "带娃家庭", "闺蜜/朋友", "独自放空"])
        vibe = st.radio("民宿整体风格？", ["现代极简", "原木治愈", "乡野质朴", "高级野奢"])
        experience = st.radio("最棒的体验是什么？", ["溯溪玩水", "农事采摘", "庭院生活", "躺平发呆"])
        persona = st.radio("房东是什么类型的？", ["热情土著", "返乡青年", "隐形管家", "亲切长辈"])
        
        submitted = st.form_submit_button("开始生成营销方案")
        
        if submitted:
            user_data = {"audience": audience, "vibe": vibe, "experience": experience, "persona": persona}
            with st.spinner('正在分析您的民宿并编写文案...'):
                try:
                    st.session_state.data = generate_xhs_content(user_data)
                    st.session_state.current_step = 'output'
                    st.rerun()
                except Exception as e:
                    st.error(f"生成失败，请检查 API 设置: {e}")

# --- UI: OUTPUT MODULE ---
elif st.session_state.current_step == 'output':
    st.title("🎉 您的 7 天营销内容包")
    st.write("点击下方天数查看，直接复制去小红书发布吧！")
    
    # Progress Bar
    st.progress(1.0)
    
    # Carousel (Tabs)
    tabs = st.tabs([f"第 {i+1} 天" for i in range(7)])
    
    for i, tab in enumerate(tabs):
        day_key = f"day{i+1}"
        content = st.session_state.data['days'][day_key]
        
        with tab:
            st.subheader(content['title'])
            # st.code provides an automatic "Copy" button in the top right
            st.code(f"{content['title']}\n\n{content['body']}\n\n{content['hashtags']}", language=None)
            
            if st.button(f"标记第 {i+1} 天已发布", key=f"btn_{i}"):
                st.balloons()
                st.success("太棒了！继续加油！")

    if st.button("返回重新生成"):
        st.session_state.current_step = 'input'
        st.rerun()