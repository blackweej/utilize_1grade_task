import matplotlib.pyplot as plt
import io

def visualize_task(tasks, completion_rates):

    plt.rc('font', family='Malgun Gothic')
    plt.figure(figsize=(10, 6))
    bars = plt.barh(tasks, completion_rates, color='#2196F3', edgecolor='none', height=0.6) #파이프 라인 입력 형태는 원하는 테스크 이름 입력해서 전달
    
    plt.title('업무별 달성률 현황', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('달성률 (%)', fontsize=12, labelpad=10)
    plt.xlim(0, 110) 
    plt.gca().invert_yaxis()
    
    plt.grid(axis='x', linestyle='--', alpha=0.5)

    for bar in bars:
        width = bar.get_width()
        plt.text(width + 2,          
                 bar.get_y() + bar.get_height()/2, 
                 f'{width}%',         
                 va='center',             
                 ha='left',             
                 fontsize=11, 
                 fontweight='bold')

    plt.tight_layout()

    img_buf = io.BytesIO()     
    plt.savefig(img_buf, format='png', dpi=300) 
    img_buf.seek(0)         
    plt.close()           
    
    return img_buf.getvalue() # 이미지 바이트 리턴