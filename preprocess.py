DATA_FILE = './data/jpn_sentences.tsv'

# TSV 로드 함수
def load_tsv(filepath):
    japanese_sentences = []

    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.replace('\n', '').split('\t')
            japanese_sentences.append(line[-1])

    final_count = len(japanese_sentences)
    print(f"추출된 문장 {final_count}개")

    return japanese_sentences

# 문장 전처리 함수
def get_all_sentences():
    all_sentences = []
    
    all_sentences.extend(load_tsv(DATA_FILE))

    unique_sentences = list(set(all_sentences))
    print(f"중복 제거 후 문장 {len(unique_sentences)}개")

    MIN_LENGTH = 5 
    filtered_sentences = []
    for s in unique_sentences:
        if s and len(s) >= MIN_LENGTH: # 5글자 이상인 문장만 통과
            filtered_sentences.append(s)
            
    final_count = len(filtered_sentences)
    print(f"{MIN_LENGTH}글자 이하 문장 제거 후 최종 {final_count}개 문장 준비 완료.")
    
    return filtered_sentences