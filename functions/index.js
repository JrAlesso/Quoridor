// Cloud Function do Quoridor Online: apaga a sessao de um jogador
// quando o SAIR nao consegue apagar direto pelo app.
//
// Por que precisa de funcao: as regras do Firestore so deixam o DONO
// apagar a propria sessao (request.auth.uid == uid). Mas o navegador
// so guarda UM login do Firebase por vez: com duas abas e duas contas
// diferentes, o Auth ja virou a outra conta quando o SAIR e apertado,
// entao o apagar direto e negado ("Missing or insufficient
// permissions") e a sessao fica presa. A funcao usa o Admin SDK
// (pode apagar qualquer sessao), mas so apaga se o tabId enviado
// for o mesmo tabId gravado na sessao — ou seja, so a aba dona da
// sessao consegue apagar ela. Ninguem apaga a sessao dos outros.
//
// Deploy: firebase deploy --only functions  (regiao padrao us-central1)

const functions = require('firebase-functions');
const admin = require('firebase-admin');

admin.initializeApp();
const db = admin.firestore();

exports.encerrarSessao = functions.https.onRequest(async (req, res) => {
    res.set('Access-Control-Allow-Origin', '*');
    res.set('Access-Control-Allow-Headers', 'Content-Type');
    res.set('Access-Control-Allow-Methods', 'POST, OPTIONS');
    if (req.method === 'OPTIONS') {
        res.status(204).send('');
        return;
    }
    if (req.method !== 'POST') {
        res.status(405).json({ ok: false, reason: 'method' });
        return;
    }
    try {
        const body = req.body || {};
        const uid = body.uid;
        const tabId = body.tabId;
        const deviceId = body.deviceId;
        if (!uid || typeof uid !== 'string') {
            res.status(400).json({ ok: false, reason: 'uid' });
            return;
        }
        const ref = db.collection('sessions').doc(uid);
        const snap = await ref.get();
        if (!snap.exists) {
            res.json({ ok: true, deleted: false, reason: 'no-session' });
            return;
        }
        const d = snap.data() || {};
        let allowed = false;
        if (d.tabId && tabId && d.tabId === tabId) allowed = true;
        else if (!d.tabId && d.deviceId && deviceId && d.deviceId === deviceId) allowed = true;
        if (!allowed) {
            res.json({ ok: false, deleted: false, reason: 'not-owner-tab' });
            return;
        }
        await ref.delete();
        res.json({ ok: true, deleted: true });
    } catch (e) {
        console.error('encerrarSessao erro:', e);
        res.status(500).json({ ok: false, reason: 'error' });
    }
});
