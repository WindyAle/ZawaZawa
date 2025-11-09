import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
from gtts import gTTS
import io
import os

# --- 0. 설정: DB 및 모델 정보 ---
# build_index.py와 *반드시* 동일한 설정을 사용해야 합니다.
MODEL_NAME = 'paraphrase-multilingual-MiniLM-L12-v2'
DB_PATH = './chroma_db'
COLLECTION_NAME = 'japanese'

# --- 1. ChromaDB 리소스 로드 (앱 실행 시 1회) ---
@st.cache_resource
def load_chroma_collection():
    """
    ChromaDB 클라이언트와 컬렉션을 로드합니다.
    Streamlit 앱은 DB에 '읽기 전용'으로 접근합니다.
    """
    print("ChromaDB 로딩 시도...")
    try:
        # DB가 저장된 로컬 경로를 지정합니다.
        client = chromadb.PersistentClient(path=DB_PATH)
        
        # 쿼리를 벡터로 변환하기 위해, DB 생성 시 사용했던 동일한 모델을 지정합니다.
        embed_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=MODEL_NAME
        )
        
        # DB에서 기존에 생성된 컬렉션을 '가져옵니다'.
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=embed_func
        )
        print("ChromaDB 컬렉션 로드 완료.")
        return collection
    except Exception as e:
        print(f"ChromaDB 로드 실패: {e}")
        st.error(f"ChromaDB 로드에 실패했습니다. (DB 경로: '{DB_PATH}')")
        st.error("먼저 'build_index.py'를 실행하여 DB를 생성했는지 확인하세요.")
        return None

# --- 2. Streamlit UI 구성 ---

st.set_page_config(page_title="Talky Doki", page_icon="🇯🇵")
st.title("Talky Doki")
st.write("검색어 기반 가장 유사한 일본어 예문을 검색합니다.")

# DB 폴더 존재 여부 확인
if not os.path.exists(DB_PATH):
    st.error(f"데이터베이스 폴더('{DB_PATH}')를 찾을 수 없습니다.")
    st.warning("먼저 `build_index.py`를 실행하여 DB를 생성해주세요.")
else:
    # 리소스 로드 시도
    collection = load_chroma_collection()

    if collection:
        # 사용자 입력 UI
        user_input = st.text_input("검색할 한국어 문장이나 키워드를 입력하세요:", 
                                     placeholder="예: '날씨가 좋네요', '배고파요', '취미가 뭐에요?'")
        
        # 검색 버튼
        if st.button("검색하기 🔍"):
            if user_input:
                # --- 3. ChromaDB 검색 로직 ---
                # (FAISS의 model.encode + index.search를 한 줄로 대체)
                print(f"쿼리: '{user_input}'")
                
                results = collection.query(
                    query_texts=[user_input], # 검색할 텍스트
                    n_results=5               # 상위 5개 결과 요청
                )
                
                print(f"검색 결과: {results['documents']}")

                # 4. 결과 표시
                st.subheader(f"'{user_input}'와(과) 유사한 문장:")
                
                # ChromaDB는 results['documents'][0]에 실제 문장 리스트를 반환합니다.
                found_sentences = results['documents'][0] 
                
                if not found_sentences:
                    st.info("유사한 문장을 찾지 못했습니다.")

                for sentence in found_sentences:
                    st.markdown("---")
                    st.markdown(f"### {sentence}") # 원본 문장 바로 표시
                    
                    # --- 5. TTS 기능 ---
                    try:
                        tts = gTTS(text=sentence, lang='ja')
                        fp = io.BytesIO()
                        tts.write_to_fp(fp)
                        st.audio(fp, format='audio/mp3')
                    except Exception as e:
                        st.error(f"음성(TTS) 생성 중 오류 발생: {e}")
                        print(f"TTS 오류: {e}")
            
            else:
                st.warning("검색어를 입력해주세요.")