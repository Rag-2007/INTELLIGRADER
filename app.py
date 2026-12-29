import streamlit as st
import time
from services import services

with open('assets/style.css') as f :
    st.markdown(f'''<style>{f.read()}</style>''',unsafe_allow_html=True)

st.title('INTELLIGRADER')
if 'islogin' not in st.session_state:
    st.session_state['islogin'] = False
    st.session_state['isregister']=False
    st.session_state['Student']=False
    st.session_state['Teacher']=False
    st.session_state['content']=[]
    st.session_state['Summary']=False
    st.session_state['chatbot']=False
    st.session_state['dept']=''
    st.session_state['id']=''
    st.session_state['rollno']=''
    st.session_state['messages'] = []
    st.session_state['show'] = False
    st.session_state['see_yt']=False
def logout():
    st.session_state['islogin'] = False
    st.session_state['isregister']=False
    st.session_state['Student']=False
    st.session_state['Teacher']=False
    st.session_state['content']=[]
    st.session_state['Summary']=False
    st.session_state['chatbot']=False
    st.session_state['dept']=''
    st.session_state['id']=''
    st.session_state['rollno']=''
    st.session_state['messages'] = []
    st.session_state['show'] = False
    st.session_state['see_yt']=False
if not st.session_state['islogin']:
    tab1,tab2=st.tabs(["Student Login","Teacher Login"])
    with tab1:
        st.header('STUDENT AUTHENTICATION 👨🏻‍🎓')
        f={
            'rollno':None,
            'password':None
        }
        with st.form(key="Student_login"):
            f['rollno']=st.text_input("Enter the Roll Number:")
            f['password']=st.text_input("Enter Password:",type="password")
            submit=st.form_submit_button("Login")
        if submit:
            if not all(f.values()):
                st.warning("Fill Completely!")
            else:
                row=services.student_login(f['rollno'],f['password'])
                if row :
                    st.success("Logged in Sucessfully!")
                    st.session_state['islogin']=True
                    st.session_state['isregister']=True
                    st.session_state['rollno']=f['rollno']
                    st.session_state['Student']=True
                    st.rerun()
                else:
                    st.warning("Invalid Credentials")
        if st.button("Sign up",key="studsignup"):
                st.session_state['islogin']=True
                st.session_state['isregister']=False
                st.session_state['Student']=True
                st.session_state['Teacher']=False
                st.rerun()
    with tab2:
        st.header('TEACHER AUTHENTICATION 👨‍🏫')
        f={
            'id':None,
            'password':None
        }
        with st.form(key="Teacher_login"):
            f['id']=st.text_input("Enter the ID:")
            f['password']=st.text_input("Enter Password:",type="password")
            submit=st.form_submit_button("Login")
        if submit:
            if not all(f.values()):
                st.warning("Fill Completely!")
            else:
                row=services.teacher_login(f['id'],f['password'])
                if row:
                    st.success("Logged in Sucessfully!")
                    st.session_state['id']=f['id']
                    st.session_state['dept']=row[3]
                    st.session_state['islogin']=True
                    st.session_state['isregister']=True
                    st.session_state['Teacher']=True
                    st.rerun()
                else:
                    st.warning("Invalid Credentials")
                    st.rerun()

        if st.button("Sign up"):
                st.session_state['islogin']=True
                st.session_state['isregister']=False
                st.session_state['Teacher']=True
                st.session_state['Student']=False
                st.rerun()
elif  not st.session_state['isregister']:    
    if st.session_state['Student']:
        f={
        "rollno":None,
        "password1":None,
        "password2":None,
    }
        with st.form(key='reg-stu-frm') :
            st.subheader('NEW-STUDENT REGISTRATION 💻')
            f['rollno'] = st.text_input('Enter your Roll Number')
            f['password1'] = st.text_input('Enter Password',type='password')
            f['password2'] = st.text_input('Re Enter Password',type='password')
            submit = st.form_submit_button('REGISTER')
        if submit:
            if not all(f.values()):
                st.error("Fill Completely!")
            elif f['password1']!=f['password2']:
                st.error("Password Mismatch!")
            else:
                if services.register_student(f['rollno'],f['password1']):
                    st.success("Registered in Sucessfully!")
                    st.session_state['islogin']=False
                    st.session_state['isregister']=True
                    st.rerun()
                else:
                    st.warning("User Already Exist")
                    time.sleep(1)
                    st.rerun()
        if st.button("Back"):
            st.session_state['islogin']=False
            st.session_state['isregister']=False
            st.session_state['Student']=False
            st.session_state['Teacher']=False
            st.rerun()
    if st.session_state['Teacher']:
        f={
            "id":None,
            "password1":None,
            "password2":None,
            "dept":None
        }
        with st.form(key='tech-reg-frm') :
            st.subheader('NEW-TEACHER REGISTRATION 💻')
            f['id'] = st.text_input('Enter your ID')
            f['dept'] = st.text_input('Enter your Department')
            f['password1'] = st.text_input('Enter Password',type='password')
            f['password2'] = st.text_input('Re Enter Password',type='password')
            submit= st.form_submit_button('REGISTER')
        if submit:
            if not all(f.values()):
                st.error("Fill Completely!")
            elif f['password1']!=f['password2']:
                st.error("Pasword Miss Match!")
            else:
                if services.register_teacher(f['id'],f['password1'],f['dept']):
                    st.success("Registered in Sucessfully!")
                    st.session_state['islogin']=False
                    st.session_state['isregister']=True
                    st.rerun()
                else:
                    st.warning("User Already Exist")
                    time.sleep(1)
                    st.rerun()
        if st.button("Back"):
            st.session_state['islogin']=False
            st.session_state['isregister']=False
            st.session_state['Student']=False
            st.session_state['Teacher']=False
            st.rerun()
else:
    if st.session_state['Student']:

        if not st.session_state['Summary']:
            tab1,tab2= st.tabs(['Summariser','Results'])
            with tab1:

                cont=[]

                st.subheader('LECTURE SUMMARISER 🤖')
                ans = st.selectbox('Choose File Format', ['--SELECT--','PPT', 'PDF'])
                file=None
                if ans == 'PPT':
                    file = st.file_uploader('UPLOAD THE PPT FILE', type=['ppt', 'pptx'])
                    if file:
                        cont = services.extract_ppt_text(file)
                        try:
                            summary = services.summarize_content(
                                cont, st.secrets['openai_apikey1'], st.secrets['openai_apibase'], st.warning
                            )
                            st.write(summary)
                        except Exception:
                            st.error('Summary failed. Check the API settings, model access, and document size.')
                elif ans == 'PDF':
                    file = st.file_uploader('UPLOAD THE PDF FILE', type=['pdf'])
                    if file:
                        cont = services.extract_pdf_text(file)
                        try:
                            summary = services.summarize_content(
                                cont, st.secrets['openai_apikey1'], st.secrets['openai_apibase'], st.warning
                            )
                            st.write(summary)
                        except Exception:
                            st.error('Summary failed. Check the API settings, model access, and document size.')
                next=st.button('CONTENT CHAT')
                if (ans=='--Select--' and next) or ( ans !='--Select--' and next and not file):
                    st.warning("Upload The File!")
                elif next:
                    st.session_state['Summary']=True
                    st.session_state['chatbot']=False
                    st.session_state['content']=cont
                    st.rerun()
                if st.button('Logout',key='summmary'):
                    logout()
                    st.rerun()
            
            with tab2:
                if 'is_done' not in st.session_state:
                    st.session_state['is_done'] = False
                    st.session_state['marks'] = []
                    st.session_state['suggest'] = []
                    st.session_state['dept'] = []
                    st.session_state['selected_sub'] = None
                    st.session_state['indices'] = []
                    st.session_state['selected_paper'] = None

                st.header('RESULTS AND IMPROVEMENTS 📈')

                if not st.session_state['dept']: 
                    resp = services.student_results(st.session_state['rollno'])
                    if resp:
                        st.session_state['dept'] = [r[0] for r in resp]
                        st.session_state['marks'] = [r[1] for r in resp]
                        st.session_state['suggest'] = [r[2] for r in resp]

                if not st.session_state['dept']:
                    st.info("No results found for this roll number.")
                else:
                    subjects = list(dict.fromkeys(st.session_state['dept']))

                    with st.form(key='stu-res-frm'):
                        sub = st.selectbox(
                            'Select the Subject',
                            subjects,
                            index=subjects.index(st.session_state['selected_sub'])
                            if st.session_state['selected_sub'] in subjects else 0
                        )
                        is_done = st.form_submit_button('ENTER')

                    if is_done:
                        st.session_state['selected_sub'] = sub
                        st.session_state['indices'] = [
                            i for i, d in enumerate(st.session_state['dept']) if d == sub
                        ]

                if st.session_state['selected_sub']:
                        names = [
                            f"{st.session_state['selected_sub']}-{j+1}"
                            for j in range(len(st.session_state['indices']))
                        ]

                        with st.form(key='subs-form-lst'):
                            paper = st.selectbox(
                                'Select the Paper',
                                names,
                                index=names.index(st.session_state['selected_paper'])
                                if st.session_state['selected_paper'] in names else 0
                            )
                            if st.form_submit_button('SHOW') :
                                st.session_state['show'] = True

                        if st.session_state['show']:
                            st.session_state['selected_paper'] = paper
                            j = int(paper.split('-')[-1]) - 1
                            real_index = st.session_state['indices'][j]

                            st.subheader("Result:")
                            st.write("Marks:", st.session_state['marks'][real_index])
                            st.write("Suggestion:", st.session_state['suggest'][real_index])

                            if st.button("See youtube Explaination!") :
                                    st.session_state['see_yt'] = True 

                            if st.session_state['see_yt'] :        
                                    reply = services.youtube_search_prompt(
                                        st.session_state['suggest'][real_index],
                                        st.secrets['openai_apikey1'],
                                        st.secrets['openai_apibase'],
                                        st.warning,
                                    )
                                    st.session_state['query'] =reply
                                    query=st.session_state['query']
                                    if query.strip():
                                        results = services.search_youtube(
                                            query,
                                            st.secrets['youtube_apikey'],
                                            st.secrets['YOUTUBE_API_SERVICE_NAME'],
                                            st.secrets['YOUTUBE_API_VERSION'],
                                        )
                                        if results:
                                            st.subheader("Search Results:")
                                            for title, url in results:
                                                st.markdown(f"**{title}**  \n[{url}]({url})")
                                                st.video(url)
                                        else:
                                            st.warning("No results found.")
                                    else:
                                        st.error("Please enter a search query.")



                if st.button('Logout',key='evaulation'):
                    logout()
                    st.rerun()
                        
        elif not st.session_state['chatbot']:

            instructions = """
            You are an AI assistant with two modes:
            1. *Factual mode* – When the question is about the provided PDF, answer using its content first.
            2. *Creative fallback mode* – If the answer is not found in the PDF, say: "Not found in document." Then, provide your best answer using your own knowledge or creativity.

            Rules:
            - Always clearly separate the factual part from the creative part.
            - Never fabricate content when claiming it is from the PDF.
            - Keep responses concise unless the user asks for more detail.
            """

            system_prompt = instructions + "\n\n--- PDF Content Start ---\n" + st.session_state['content'] + "\n--- PDF Content End ---"


            if st.session_state['messages']==[]:
                st.session_state['messages'] = [{'role':'system','content':system_prompt}]


            st.subheader('CHAT WITH THE CONTENT 👨🏻‍💻')

            with st.sidebar:
                st.sidebar.title("Model Parameters")
                temperature = st.sidebar.slider('Temperature', min_value=0.0, max_value=2.0, value=0.7, step=0.1)
                max_tokens = st.sidebar.slider('Token Limit', min_value=1, max_value=4096, value=3000, step=64)
                if st.sidebar.button("Change File"):
                    st.session_state['Summary']=False
                    st.session_state['messages']=[]
                    st.session_state['content']=[]
                    st.rerun()
                if st.sidebar.button('Logout'):
                    logout()
                    st.rerun()

            for message in st.session_state['messages'][1:]:
                with st.chat_message(message['role']):
                    st.markdown(message['content'])

            prompt = st.chat_input('Ask Your Doubt')
            if prompt:
                st.session_state['messages'].append({"role": "user", "content": prompt})

                reply = services.chat_about_content(
                    st.session_state['messages'],
                    st.secrets['openai_apikey1'],
                    st.secrets['openai_apibase'],
                    temperature,
                    max_tokens,
                    st.warning,
                )
                st.session_state['messages'].append({"role": "assistant", "content": reply})
                for message in st.session_state['messages'][-2:]:
                    with st.chat_message(message['role']):
                        st.markdown(message['content'])
                st.rerun()

                
    elif st.session_state['Teacher']:
        if 'submit1' not in st.session_state :
            st.session_state['submit1'] = False 

        if 'submit2' not in st.session_state :
            st.session_state['submit2'] = False 

        st.header('STUDENT EVALUATOR 👨‍🏫')

        rolls = services.student_rolls()
        dept = st.session_state['dept']
        print(dept)
        roll= None
        with st.form(key='ev-frm'):
            roll = st.selectbox('Select the Student-Roll',rolls)
            ans = st.selectbox(
                'Choose mode of Evaluation',
                ['Student-Paper & Answer-Sheet', 'Student-Paper']
            )
            sub=st.form_submit_button('SUBMIT')
            if sub:
                st.session_state['submit1']=True

        if st.session_state['submit1'] :
            if ans == "Student-Paper & Answer-Sheet":
                with st.form(key='q-form'):
                    st.subheader('Upload Student Paper and Answer Sheet 🧾')
                    script = st.file_uploader('Upload Student Paper', type=['pdf'])
                    key = st.file_uploader('Upload Answer Sheet', type=['pdf'])
                    submit2 = st.form_submit_button('UPLOAD')
                if submit2:
                    st.session_state['submit2']=True
            
                if st.session_state['submit2'] :
                    if not key or not script :
                        st.warning('Please Upload Both Files')
                        st.session_state['submit2'] = False 
                    else :
                        paper = services.extract_pdf_text(script)
                        answer = services.extract_pdf_text(key)
                        ans = services.evaluate_paper(
                            paper,
                            dept,
                            st.secrets['openai_apikey2'],
                            st.secrets['openai_apibase'],
                            answer,
                        )
                        st.text(ans)
                        services.save_grade_response(
                            st.session_state['id'], st.session_state['dept'], roll, ans
                        )


            elif ans == "Student-Paper":
                with st.form(key='q,a-form'):
                    st.subheader('Upload Student Paper')
                    script = st.file_uploader('Upload Student Paper', type=['pdf'])
                    submit2 = st.form_submit_button('UPLOAD')

                if submit2:
                    if not script:
                        st.warning('⚠ Please upload the student paper')
                    else:
                        paper = services.extract_pdf_text(script)
                        ans = services.evaluate_paper(
                            paper,
                            dept,
                            st.secrets['openai_apikey2'],
                            st.secrets['openai_apibase'],
                        )
                        st.text(ans)
                        services.save_grade_response(
                            st.session_state['id'], st.session_state['dept'], roll, ans
                        )
        if st.button('Logout'):
            logout() 
            st.rerun()
