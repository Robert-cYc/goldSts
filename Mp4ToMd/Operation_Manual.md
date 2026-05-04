# Axiom 圖表建立與標籤管理操作手冊

本手冊旨在引導使用者透過 Axiom 平台建立全新的數據圖表，並學習如何從伺服器中篩選並新增所需的數據標籤，最後將設定好的圖表儲存至指定的目錄。

---

## Step 1: 建立新圖表
在 Axiom 主畫面或檔案功能表中啟動新圖表的建立程序。

![Step 1](images/step1.png)
> 畫面說明：畫面中央顯示「CREATE FILE」視窗，包含「CHART」與「APPLICATION」兩個大按鈕，背景為 Axiom 的檔案管理介面。

💡 小技巧：如果您已經開啟了一個圖表，可以從左上角的漢堡選單（Hamburger Menu）中選擇「New Chart」來建立新圖表。

---

## Step 2: 開啟新增趨勢介面
在新建立的空白圖表中，點擊連結或按鈕以開始加入數據。

![Step 2](images/step2.png)
> 畫面說明：黑色背景的空白圖表中央顯示「No trends have been added to this chart. Add trends or open a chart.」的文字提示，滑鼠正指向「Add trends」連結。

---

## Step 3: 瀏覽與篩選數據標籤
在「ADD TRENDS」視窗中，從左側的節點路徑找到對應的設備或數據源，並在右側勾選所需的標籤。

![Step 3](images/step3.png)
> 畫面說明：視窗左側顯示樹狀結構（Branches），如 Localhost > Canary Historian 等；右側則是標籤列表（Tags），頂部有搜尋列。

💡 小技巧：在搜尋列中使用關鍵字並以「空白」分隔，可進行多重篩選；在關鍵字前加上驚嘆號「!」可排除包含該字詞的標籤。

---

## Step 4: 進階設定與屬性顯示
點擊視窗右上角的齒輪圖示，可進行伺服器連線設定或開啟進階顯示選項。

![Step 4](images/step4.png)
> 畫面說明：「ADD TRENDS」視窗右上角的齒輪圖示被點擊，彈出設定選單，包含「Include Sub-Nodes」與「Include Properties」勾選項。

⚠️ 注意：預設情況下「Include Sub-Nodes」是開啟的，這會顯示該節點下所有的子標籤。若想顯示數據單位或說明，請勾選「Include Properties」。

---

## Step 5: 完成標籤新增
選取完畢後，將數據加入圖表並回到主畫面觀察即時趨勢。

![Step 5](images/step5.png)
> 畫面說明：點擊右下角的「ADD & CLOSE」按鈕後，背景出現多條不同顏色的波動曲線，代表已成功匯入數據標籤。

💡 小技巧：按住鍵盤上的 `Shift` 鍵可以一次選取多個連續的標籤。

---

## Step 6: 儲存圖表設定
將目前的圖表配置儲存至個人或公共資料夾中。

![Step 6](images/step6.png)
> 畫面說明：使用者點擊左上角漢堡選單後選擇「Save As」，彈出「SAVE CHART」視窗，底部「Filename」欄位正在輸入「My Chart」。

⚠️ 注意：請確保選擇正確的儲存路徑（如 Public 或個人用戶資料夾），以免日後找不到檔案。

---

## 操作完成結果
完成上述步驟後，您已成功建立一個包含自定義數據標籤的即時趨勢圖表，並將其命名存檔。未來只需透過「Open」功能即可快速載入此配置。
