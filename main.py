from step8_pdf_compiler import compile_translation_to_pdf
from config import API_KEY, BASE_URL, LLM_MODEL
from arxiv_translator import translate_arxiv_paper
from pathlib import Path
import json
def compile_my_translated_latex(id):
    """
    编译 arxiv_2503.04059_translated.tex 这个翻译后的 LaTeX 文件
    """
    # 路径配置
    base_dir = Path(f"./arxiv_cache/{id}")
    tex_file = Path(f"./output/arxiv_{id}_translated.tex")
    source_dir = base_dir / "extract"
    output_dir = Path(f"./output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 读取 LaTeX 内容
    if not tex_file.exists():
        raise FileNotFoundError(f"找不到翻译后的tex文件: {tex_file}")
    latex_content = tex_file.read_text(encoding="utf-8")

    # 调用编译器
    success, result = compile_translation_to_pdf(
        latex_content=latex_content,
        output_name="translated",
        arxiv_id=id,
        output_dir=str(output_dir),
        source_dir=str(source_dir)
    )

    if success:
        print(f"✅ 编译成功，PDF 文件路径: {result}")
    else:
        print(f"❌ 编译失败，错误信息: {result}")

    return success, result


def main():
    """
    主函数，演示Arxiv翻译器的使用方法
    """
    print("=" * 70)
    print("Arxiv论文翻译器）")
    print("=" * 70)
    
        
    # 选择
    try:
        
        manual_id = input("请输入一个arxiv ID:\n> ").strip()
        if manual_id == "q":
            print("退出程序")
            exit()
        selected_ids = [manual_id]
        print(f"翻译文章: {manual_id}")
        
            
    except KeyboardInterrupt:
        print("\n用户中断，使用默认测试用例")
        selected_ids = [test_cases[0]["arxiv_id"]]
    except:
        print("输入无效，使用默认测试用例")
        selected_ids = [test_cases[0]["arxiv_id"]]
    
    # 翻译结果统计
    results_summary = {"success": [], "failed": []}
    with open("D:\\code\\chinarxiv\\all_terms.json", "r", encoding="utf-8") as f:
        user_terms = json.load(f)
    
    # 开始翻译
    for arxiv_id in selected_ids:
        print(f"\n{'='*50}")
        print(f"开始翻译: {arxiv_id}")
        print(f"{'='*50}")
        
        success, result = translate_arxiv_paper(
            arxiv_input=arxiv_id,
            output_dir="./output",
            compile_pdf=True,
            api_key=API_KEY,
            base_url=BASE_URL,
            llm_model=LLM_MODEL,
            user_terms=user_terms
        )
        
        if success:
            print(f"✅ 翻译成功: {arxiv_id}")
            print(f"结果: {result}")
            results_summary["success"].append((arxiv_id, result))
        else:
            print(f"❌ 翻译失败: {arxiv_id}")
            print(f"错误: {result}")
            results_summary["failed"].append((arxiv_id, result))
    
    # 输出统计结果
    print(f"\n{'='*70}")
    print("翻译结果统计")
    print(f"{'='*70}")
    
    if results_summary["success"]:
        print("✅ 成功的文章:")
        for arxiv_id, path in results_summary["success"]:
            print(f"  - {arxiv_id} -> {path}")
    else:
        print("⚠️ 没有文章翻译成功")
    
    if results_summary["failed"]:
        print("\n❌ 失败的文章:")
        for arxiv_id, error in results_summary["failed"]:
            print(f"  - {arxiv_id} -> 错误: {error}")
    else:
        print("\n✅ 没有翻译失败的文章")
    
    print(f"\n{'='*70}")
    print("Arxiv翻译器运行结束")
    print(f"{'='*70}")

if __name__ == "__main__":
    main()
    # compile_my_translated_latex("2212.07289")