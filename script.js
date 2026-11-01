const contestForm = document.getElementById("contest-form");
const contestInput = document.getElementById("contest-name");
const contestButton = document.getElementById("contest-button");
const contestResult = document.getElementById("contest-result");

const testForm = document.getElementById("test-form");
const testContestInput = document.getElementById("test-contest-name");
const problemSelect = document.getElementById("problem-name");
const testButton = document.getElementById("test-button");
const testResult = document.getElementById("test-result");

async function requestJson(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }
    return data;
}

function showDetails(summary, output) {
    const details = document.createElement("details");
    const heading = document.createElement("summary");
    const pre = document.createElement("pre");

    heading.textContent = summary;
    pre.textContent = output || "ログはありません。";

    details.append(heading, pre);
    return details;
}

// コンテスト作成
contestForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const contestName = contestInput.value.trim();

    contestButton.disabled = true;
    contestResult.className = "";
    contestResult.textContent = "サンプルを取得しています...";

    try {
        const data = await requestJson("/api/contest", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({contest_name: contestName}),
        });

        contestResult.textContent = "";
        contestResult.append(
            document.createTextNode(`${contestName} の取得が完了しました。`),
            showDetails("実行ログ", data.output)
        );

        testContestInput.value = contestName;
        await loadProblems();
    } catch (error) {
        contestResult.className = "error";
        contestResult.textContent = error.message;
    } finally {
        contestButton.disabled = false;
    }
});

// 問題一覧を自動取得
async function loadProblems() {
    const contestName = testContestInput.value.trim();

    problemSelect.disabled = true;
    testButton.disabled = true;
    problemSelect.innerHTML = "";

    if (!contestName) {
        problemSelect.innerHTML =
            '<option value="">コンテスト名を入力してください</option>';
        return;
    }

    try {
        const data = await requestJson(
            `/api/problems?contest_name=${encodeURIComponent(contestName)}`
        );

        if (data.problems.length === 0) {
            throw new Error("問題フォルダが見つかりません");
        }

        for (const problem of data.problems) {
            const option = document.createElement("option");
            option.value = problem;
            option.textContent = problem.toUpperCase();
            problemSelect.appendChild(option);
        }

        problemSelect.disabled = false;
        testButton.disabled = false;
    } catch (error) {
        problemSelect.innerHTML =
            '<option value="">問題が見つかりません</option>';
        testResult.className = "error";
        testResult.textContent = error.message;
    }
}

// 入力欄からフォーカスが外れたら問題一覧を取得
testContestInput.addEventListener("change", loadProblems);

// コンテスト名を変更したら、古い問題一覧を無効化
testContestInput.addEventListener("input", () => {
    problemSelect.disabled = true;
    testButton.disabled = true;
    problemSelect.innerHTML =
        '<option value="">コンテスト名を確定してください</option>';
});

// テスト実行
testForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const contestName = testContestInput.value.trim();
    const problemName = problemSelect.value;

    testButton.disabled = true;
    testResult.className = "";
    testResult.textContent = "テスト実行中...";

    try {
        const data = await requestJson("/api/test", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                contest_name: contestName,
                problem_name: problemName,
            }),
        });

        testResult.textContent = "";
        testResult.className = data.success ? "success" : "error";
        testResult.append(
            document.createTextNode(
                data.success ? "テスト成功" : "テスト失敗"
            ),
            showDetails("テストログ", data.output)
        );
    } catch (error) {
        testResult.className = "error";
        testResult.textContent = error.message;
    } finally {
        testButton.disabled = false;
    }
});
