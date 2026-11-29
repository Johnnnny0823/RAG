export function ResearchGuide() {
  return (
    <section className="research-panel mt-6 scroll-mt-4" id="research-guide" aria-labelledby="research-guide-title" tabIndex={-1}>
      <h2 id="research-guide-title">PatentScope AI 使用指南</h2>
      <p className="my-2 text-slate-700">
        PatentScope AI 源於一個問題：有了研發構想，卻還不熟悉專利關鍵字和分類，怎麼開始查？這個專案讓發明人、學生和研發團隊用繁體中文描述構想，從已匯入的臺灣公開專利找相關技術，再回到官方原文核對。
      </p>
      <h3 className="mt-4">第一次使用</h3>
      <ol className="my-2 list-decimal space-y-1 pl-5">
        <li>在專利研究輸入發明構想，也可以帶入範例。</li>
        <li>按 AI 拆解技術特徵，檢查模型整理的項目，補上遺漏的技術或檢索詞。</li>
        <li>搜尋臺灣專利，點開候選文件查看請求項與官方來源。需要留存時，登入工作台再使用搜尋並保存。</li>
      </ol>
      <h3 className="mt-4">App 產品研究</h3>
      <p className="my-2">整理產品需求與客群，另外確認可對外送出的公開關鍵詞。從 GitHub 與臺灣 App Store 找候選，逐項核對公開描述，再用最小原型驗證差異。登入後可保存產品研究與下載報告。</p>
      <h3 className="mt-4">各區功能</h3>
      <dl className="my-2 space-y-3">
        <div><dt>發明構想與進階篩選</dt><dd>編輯技術特徵、設定必要項目，並依公開／公告日期、分類或申請人縮小範圍。清除本次構想只會清掉目前的編輯和結果。</dd></div>
        <div><dt>檢索結果與專利詳情</dt><dd>查看結果順位、公開或公告版本、原文與來源。使用技術比對時，請展開原文定位核對引用。</dd></div>
        <div><dt>專利號碼與公報 PDF 查詢</dt><dd>有申請號、公開號或公告號時可直接查個案。公報 PDF 檢索則搜尋已匯入的公報文字。</dd></div>
        <div><dt>研究工作台</dt><dd>登入後可建立專案、保存搜尋與比對、收藏專利、寫筆記、查看歷史並匯出 PDF。</dd></div>
        <div><dt>語料涵蓋與服務狀態</dt><dd>查看目前索引範圍、最近匯入批次和服務是否就緒。從正式網站安裝的 PWA 也共用這些功能。</dd></div>
      </dl>
      <details className="mt-4 border-t border-slate-200 pt-3">
        <summary>專案歷史</summary>
        <ul className="my-2 list-disc space-y-1 pl-5">
          <li>第一階段建立官方專利匯入與版本管理，加入混合檢索及原文引用。</li>
          <li>接著加入私人研究工作台、背景搜尋及 PDF，並驗收本機部署。</li>
          <li>第二階段擴大官方測試語料，加入已知專利回找評估、細粒度技術拆解和證據支持檢查。</li>
        </ul>
      </details>
      <p className="mt-4 text-sm text-slate-700">結果涵蓋已索引的官方資料，供先前技術研究參考。新穎性、可專利性及侵權仍需專業判斷。</p>
    </section>
  );
}
