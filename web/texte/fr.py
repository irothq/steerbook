# SPDX-FileCopyrightText: 2026 irot
# SPDX-License-Identifier: CC-BY-4.0
# Textes en français. Les chiffres sont des marqueurs [[...]] remplis par build.py depuis le dépôt.
# Les espaces insécables avant : ; ? ! et dans « » sont ajoutées par build.py (fr_typo).
L = {
    "code": "fr", "hreflang": "fr", "locale": "fr_FR", "name": "Français", "short": "fr",
    "slugs": {"how": "comment-ca-marche", "verify": "verifier-attestation",
              "oversight": "controle-humain-ia-reglement",
              "trailer": "declarer-utilisation-ia-commits", "faq": "questions-frequentes"},
    "nav": {"home": "Accueil", "how": "Comment ça marche", "verify": "Vérifier une attestation",
            "oversight": "Contrôle humain", "trailer": "Assisted-by dans les commits",
            "faq": "Questions fréquentes"},
    "root_desc": "Preuve open source du contrôle humain dans des sessions avec des agents IA. Choisissez votre langue.",
    "feature_list": [
        "Relevés de session signés, avec seulement des comptes, des durées et des empreintes",
        "Attestations Open Badges 3.0 sur de nombreuses sessions",
        "Attestation de supervision dérivée par des règles publiques",
        "Page de vérification sans réseau et vérificateur en ligne de commande",
        "Trailer Assisted-by pour les commits",
        "Corpus de conformité et spécification en anglais",
    ],
    "ui": {
        "skip": "Aller au contenu", "nav_label": "Principal", "lang_label": "Langue",
        "footer_label": "Pied de page",
        "code": "Code source sur GitHub", "imprint": "Mentions légales", "privacy": "Confidentialité",
        "licence": "Code : Apache-2.0. Spécification, schéma, règles et corpus : CC BY 4.0.",
        "product": "Un produit de irot",
        "not_cert": "Steerbook n’est pas une certification ni une preuve au sens du règlement sur l’IA.",
        "facts": {"metrics": "indicateurs", "cases": "cas de conformité", "tests": "fonctions de test",
                  "commands": "commandes", "levels": "niveaux"},
        "rec": {"caption": "Trois relevés de session d’exemple du dépôt (sessions fictives, clé jetable)",
                "record": "Relevé", "prompts": "Demandes", "interruptions": "Interrompues",
                "rejections": "Refusés", "corrections": "Corrections", "tool_calls": "Appels d’outils",
                "tests": "Tests ok / exécutés"},
        "cred": {"caption": "Attestation Steerbook sur ces trois relevés (vrai fichier d’exemple)",
                 "metric": "Indicateur", "value": "Valeur"},
        "supcred": {"caption": "Attestation de supervision sur {n} sessions inventées qui atteignent juste le niveau 1 (vrai fichier d’exemple)",
                    "metric": "Mesure", "value": "Valeur"},
        "levels": {"caption": "Valeurs minimales par niveau (règles aufsicht-v0.1, seuils provisoires)",
                   "measure": "Mesure", "level": "Niveau"},
        "cmds": {"caption": "L’outil en ligne de commande", "cmd": "Commande", "what": "À quoi elle sert"},
    },
    "metrics": {
        "sitzungen": "Sessions", "aktive_stunden": "Heures actives", "auftraege": "Demandes de la personne",
        "eingriffe": "Interventions en cours de tour", "unterbrechungen": "Interruptions",
        "ablehnungen": "Appels d’outils refusés", "korrekturen": "Corrections",
        "uebernahmen": "Reprises en main (proposition modifiée avant d’être acceptée)",
        "werkzeugaufrufe": "Appels d’outils de l’agent", "testlaeufe": "Exécutions de tests",
        "commits": "Commits", "korrekturquote": "Taux de correction", "ablehnungsquote": "Taux de refus",
        "eingriffe_je_stunde": "Interventions par heure active", "werkzeuge": "Outils d’agent distincts",
        "modelle": "Modèles distincts",
    },
    "sup_metrics": {
        "stufe": "Niveau atteint", "sitzungen": "Sessions", "tage": "Jours distincts avec une session",
        "aktive_stunden": "Heures actives", "auftraege": "Demandes de la personne",
        "eingriffe": "Interventions, refus et reprises en main", "eingriffsquote": "Taux d’intervention",
        "modelle": "Modèles distincts",
    },
    "commands": {
        "extract": "Relevé de session à partir d’un journal Claude Code",
        "pruefstand-adapter": "Système sous test pour l’exécuteur Conformbench (corpus de conformité)",
        "hook-sessionend": "Hook pour l’événement SessionEnd de Claude Code (non installé automatiquement)",
        "abarbeiten": "Transformer la file d’attente en relevés de session signés",
        "hook-install": "Ajouter le hook aux réglages de Claude Code (montre d’abord ce qu’il ferait ; n’écrit qu’avec --apply)",
        "hook-remove": "Retirer seulement ce hook des réglages de Claude Code (montre d’abord ; n’écrit qu’avec --apply)",
        "status": "Aperçu en lecture seule : portefeuille, relevés, file d’attente, erreurs ; les sessions arrivent-elles ?",
        "wallet": "Créer ou afficher le portefeuille (did:jwk)",
        "ausstellen": "Émettre l’attestation Steerbook",
        "aufsicht": "Dériver l’attestation de supervision par les règles publiques, ou dire ce qui manque",
        "trailer": "Trailer Assisted-by et paragraphe de changelog pour un commit",
        "commit-trailer": "Le hook git lui-même : ajoute Assisted-by de la dernière session de ce dossier au message du commit (ne bloque jamais un commit)",
        "git-hook-install": "Installer un hook git qui ajoute le trailer Assisted-by à chaque commit (montre d’abord ; n’écrit qu’avec --apply)",
        "git-hook-remove": "Retirer seulement ce hook git (montre d’abord ; n’écrit qu’avec --apply)",
        "struktur": "Contrôler la dérive du format du journal (comptes seulement ; code 1 en cas de dérive)",
        "widerrufen": "Marquer une entrée d’état comme révoquée",
        "statusliste": "Écrire la liste de révocation (W3C Bitstring Status List)",
        "pruefen": "Vérifier une attestation ; au besoin, recompter depuis les relevés et les journaux",
        "pruefseite": "Écrire la page de vérification (un fichier HTML, sans réseau)",
    },
    "pages": {},
    "faq": [],
}

P = L["pages"]

P["home"] = {
    "title": "Steerbook : preuve du contrôle humain sur les agents IA",
    "desc": "Steerbook, open source, compte dans le journal de vos agents IA ce que vous avez décidé, arrêté et refusé. Relevés signés, attestations vérifiables hors ligne.",
    "kicker": "Open source · irot Steerbook",
    "h1": "Prouver le contrôle humain dans des sessions avec des agents IA",
    "lead": "irot Steerbook compte ce que vous avez décidé, interrompu, refusé et corrigé dans une session avec un agent IA. Il lit le journal de l’agent lui-même, ne garde que des comptes, des horaires et des empreintes, et en fait des relevés signés et des attestations Open Badges que chacun peut vérifier.",
    "body": """
<div class="cta"><a class="btn" href="[[link:how]]">Comment ça marche</a><a class="btn alt" href="[[ghroot]]">Code source sur GitHub</a></div>
[[c:facts]]

<h2 id="problem">Le problème</h2>
<p>De plus en plus de projets open source, d’employeurs et de clients demandent de dire comment on a utilisé des outils d’IA. « J’ai tout relu » s’écrit vite et se vérifie mal. Pourtant, le journal de session de l’agent note déjà, ligne par ligne, ce que vous avez tapé, quand vous avez arrêté l’agent et quels appels d’outils vous avez refusés. Steerbook compte exactement cela, et rien d’autre.</p>
<p>Le <em>human in the loop</em>, l’humain dans la boucle, cesse ainsi d’être une simple affirmation. Aujourd’hui, Steerbook lit les journaux de Claude Code. Le format est ouvert pour que d’autres outils ajoutent leurs propres lecteurs.</p>

<h2 id="levels">Trois niveaux, chacun vérifiable</h2>
<div class="cards">
<div class="card"><span class="n">1</span><h3>Relevé de session</h3><p>Un petit fichier JSON par session (<code>[[schema_id]]</code>) avec seulement des comptes, des horaires et des empreintes : ni texte, ni chemins, ni noms de fichiers. Créé sur votre machine, signé avec votre clé, reproductible depuis le journal.</p></div>
<div class="card"><span class="n">2</span><h3>Attestation Steerbook</h3><p>Une attestation Open Badges 3.0 (VC-JWT, RS256) sur de nombreux relevés, avec [[n_metrics]] indicateurs comme les demandes, les interruptions, les appels refusés et les corrections.</p></div>
<div class="card"><span class="n">3</span><h3>Attestation de supervision</h3><p>Le même format, dérivé par des <a href="[[link:oversight]]#levels">règles publiques</a>. Pas d’examen, pas de cours, pas de registre de personnes, pas de procès-verbal de réception.</p></div>
</div>

<h2 id="for-whom">Pour qui</h2>
<ul>
<li><strong>Les développeuses et développeurs qui doivent déclarer l’utilisation de l’IA.</strong> Certains projets demandent un trailer <code>Assisted-by</code> dans le message de commit. Steerbook l’imprime, avec des chiffres qu’on peut étayer. <a href="[[link:trailer]]">Déclarer l’utilisation de l’IA dans les commits</a></li>
<li><strong>Les équipes qui supervisent des agents.</strong> Une définition commune de ce qu’est une demande, une interruption ou un refus, testée sur un corpus public de [[n_cases]] cas. Rien ne quitte la machine tant que vous ne l’envoyez pas.</li>
<li><strong>Les personnes qui veulent emporter une trace de leur travail de supervision.</strong> L’attestation reste dans votre propre portefeuille. Pas de compte, pas de registre, pas de serveur entre les deux.</li>
</ul>

<h2 id="example">Un exemple réel</h2>
<p>Ces chiffres sont lus dans les fichiers d’exemple du dépôt par le script qui construit ce site : trois sessions fictives du corpus de conformité, signées avec une clé jetable.</p>
[[c:rec_table]]
<p>Sur ces relevés, l’attestation Steerbook indique : sessions [[ex_sessions]], demandes de la personne [[ex_prompts]], interruptions [[ex_interruptions]], appels d’outils refusés [[ex_rejections]], appels d’outils de l’agent [[ex_tool_calls]]. Pour une session, <code>steerbook trailer</code> imprime ceci pour le message de commit (la sortie est en anglais) :</p>
[[c:trailer]]

<div class="note" id="not">
<h2>Ce que ce n’est pas</h2>
<ul>
<li>Pas une certification, pas un sceau.</li>
<li>Pas une preuve au sens de l’art. 14 ou de l’art. 26 du règlement sur l’IA. <a href="[[link:oversight]]">Pourquoi</a></li>
<li>Pas un registre de personnes ni un procès-verbal de réception.</li>
<li>Les attestations sont auto-émises. Ce qu’on peut vérifier, c’est qu’elles sont inchangées et reproductibles depuis les journaux.</li>
</ul>
</div>

<h2 id="open">Ouvert, et honnête sur ses limites</h2>
<p>Le code est sous Apache-2.0 ; la spécification, le schéma, les règles et le corpus sont sous CC BY 4.0. La <a href="[[gh:docs/SPEC.md]]">spécification</a> ([[spec_version]], brouillon du [[spec_date]]) est en anglais. Le dépôt contient [[n_tests]] fonctions de test dans [[n_test_files]] fichiers et un corpus de conformité de [[n_cases]] cas fictifs.</p>
<p>Seul le lecteur pour Claude Code existe. Un lecteur pour Cursor n’est pas construit : son format de session n’est pas spécifié publiquement et il n’y a aucun signal de refus. <a href="[[gh:docs/CURSOR.md]]">Les raisons sont écrites</a>. Les noms de commandes et la plupart des messages de l’outil sont encore en allemand.</p>
<p><a href="[[link:verify]]">Vérifier une attestation</a> · <a href="[[link:faq]]">Questions fréquentes</a></p>
""",
}

P["how"] = {
    "title": "Comment fonctionne Steerbook : du journal à l’attestation",
    "desc": "Pas à pas : Steerbook lit le journal de votre agent, écrit un relevé signé de comptes et d’empreintes et émet une attestation Open Badges qui vous appartient.",
    "kicker": "Comment ça marche",
    "h1": "Comment Steerbook transforme un journal de session en attestation",
    "lead": "Six étapes, toutes sur votre machine. Seul ce que vous choisissez de partager en sort : une attestation signée, un relevé de session ou un trailer de commit.",
    "body": """
<h2 id="steps">Les étapes</h2>
<ol class="steps">
<li><strong>Votre agent écrit son journal.</strong> Claude Code enregistre chaque session dans un fichier JSONL. Steerbook n’y change rien.</li>
<li><strong>Un hook met la session en file d’attente (facultatif).</strong> <code>steerbook hook-sessionend</code> s’exécute à la fin d’une session Claude Code, ajoute une ligne à une file d’attente et lance le traitement en arrière-plan. Il n’est jamais installé automatiquement : c’est un réglage permanent qui demande votre accord. <code>steerbook hook-install</code> montre ce qu’il ajouterait à vos réglages de Claude Code et n’écrit qu’avec <code>--apply</code> ; <code>steerbook hook-remove</code> retire exactement cette entrée. Il ne lit pas le journal, donc il reste rapide ; les tests mesurent moins d’une seconde sur un journal de 50 Mo. Sans le hook, lancez <code>steerbook extract &lt;journal.jsonl&gt;</code> à la main.</li>
<li><strong>La file d’attente devient des relevés signés.</strong> <code>steerbook abarbeiten</code> (le hook le lance ; vous pouvez aussi l’exécuter à la main) écrit un relevé par session dans <code>~/.steerbook/records/</code>. Une session poursuivie, avec un journal plus long, remplace son ancien relevé. Ce qui ne peut pas être traité est noté, avec la raison mais jamais avec du contenu, dans <code>~/.steerbook/fehler.jsonl</code> ; <code>steerbook status</code> montre si des sessions arrivent.</li>
<li><strong>Vous émettez l’attestation.</strong> <code>steerbook ausstellen -o steerbook.jwt</code> agrège les relevés en une attestation Open Badges 3.0 avec [[n_metrics]] indicateurs. Elle est valable [[valid_days]] jours et cite les relevés comme éléments de preuve.</li>
<li><strong>Au choix, l’attestation de supervision.</strong> <code>steerbook aufsicht -o aufsicht.jwt</code> applique les <a href="[[link:oversight]]#levels">règles publiques</a> ou vous dit ce qui manque pour le niveau 1.</li>
<li><strong>Chacun peut vérifier.</strong> Avec <code>steerbook pruefen</code> ou avec une seule page HTML qui n’a pas besoin de réseau. <a href="[[link:verify]]">Vérifier une attestation</a></li>
</ol>

<h2 id="record">Ce que contient un relevé de session</h2>
<ul>
<li>Le nom et la version de l’outil, les modèles vus dans la session.</li>
<li>Le début, la fin et les secondes actives (la somme des écarts de 600 secondes ou moins entre les entrées du journal).</li>
<li>Deux références salées (session et projet) que vous seul pouvez recalculer, car le sel est le vôtre.</li>
<li>L’empreinte SHA-256 et la taille du fichier de journal brut, pour pouvoir relier le relevé au journal dont il provient.</li>
<li>Des compteurs pour la personne, pour l’agent et pour le résultat (commits, exécutions de tests).</li>
<li>La version et l’empreinte des règles qui ont compté, et la liste des champs qui reposent sur une heuristique.</li>
</ul>
<p>Il ne contient ni demandes en clair, ni sorties du modèle, ni chemins, ni noms de fichiers. Chaque objet du schéma est fermé : rien d’autre ne peut s’y glisser.</p>

<h2 id="human">Ce qui compte comme la personne</h2>
<ul>
<li><strong>Demandes</strong> : les messages que vous avez tapés, y compris ceux mis en file d’attente pendant que l’agent travaillait.</li>
<li><strong>Interruptions</strong> : vous avez arrêté l’agent. <strong>Interventions</strong> : interruptions plus vos messages arrivés en cours de tour.</li>
<li><strong>Refus</strong> : appels d’outils que vous avez refusés quand on vous l’a demandé. <strong>Autorisations</strong> : appels d’outils que vous avez expressément permis quand on vous l’a demandé.</li>
<li><strong>Reprises en main</strong> : vous avez modifié la proposition de changement de l’agent avant de l’accepter.</li>
<li>Les <strong>corrections</strong> et les <strong>modifications externes</strong> sont des heuristiques, signalées comme telles dans chaque relevé.</li>
</ul>
<p>Tout ce que font les sous-agents compte pour l’agent, jamais pour vous. Les messages d’autres sessions, de planificateurs, de coordinateurs ou du système ne comptent jamais comme la personne.</p>

<h2 id="metrics">Les [[n_metrics]] indicateurs</h2>
[[c:metric_list]]
<p>Chaque indicateur a une formule publique. Les taux s’écrivent avec une décimale, calculés sur des entiers et arrondis à la moitié supérieure. L’attestation désigne les règles par leur empreinte.</p>

<h2 id="commands">L’outil en ligne de commande</h2>
[[c:commands]]
<p>Installation depuis un clone du dépôt avec Python [[python]] ou plus récent : <code>python3 -m venv .venv &amp;&amp; .venv/bin/pip install -e .</code> Les noms de commandes sont en allemand, la plupart des messages aussi ; la spécification est en anglais.</p>

<h2 id="limits">Limites à connaître</h2>
<ul>
<li>Seuls les journaux de Claude Code se lisent aujourd’hui. Le lecteur pour Cursor n’est pas construit ; le format est ouvert, d’autres peuvent ajouter des lecteurs.</li>
<li>Claude Code change le format de son journal sans prévenir. <code>steerbook struktur</code> signale les valeurs inconnues dans les champs dont dépend le comptage (code 1) : une dérive se remarque au lieu de fausser les comptes en silence.</li>
<li>Le hook ne reçoit que le journal principal. Les appels d’outils des sous-agents manquent dans le nombre d’appels de l’agent ; vos propres messages figurent de toute façon dans le journal principal.</li>
</ul>
<p>Plus : <a href="[[gh:docs/SPEC.md]]">spécification</a>, <a href="[[gh:docs/HOOK.md]]">installer le hook</a>, <a href="[[gh:docs/STRUKTUR.md]]">dérive du format</a>.</p>
""",
}

P["verify"] = {
    "title": "Vérifier une attestation Steerbook hors ligne",
    "desc": "Vérifiez une attestation Steerbook avec un fichier HTML sans réseau ou en ligne de commande, et recomptez les chiffres depuis les relevés et les journaux.",
    "kicker": "Vérification",
    "h1": "Vérifier une attestation Steerbook hors ligne",
    "lead": "Qui reçoit une attestation peut la vérifier sans faire confiance à la personne qui l’a envoyée, et sans l’envoyer nulle part. Ce site n’exécute aucun vérificateur et ne téléverse rien.",
    "body": """
<h2 id="ways">Deux façons de vérifier</h2>
<ul>
<li><strong>La page de vérification.</strong> <code>steerbook pruefseite -o verify.html</code> écrit un fichier HTML avec les contrôles et les règles connues intégrés. Il ne charge rien depuis le réseau. Ouvrez-le dans un navigateur, collez l’attestation ou chargez le fichier, et ajoutez au besoin une liste de révocation. La signature est contrôlée par WebCrypto du navigateur, ce qui fonctionne depuis un fichier local ou en https. Les textes de cette page sont aujourd’hui en allemand.</li>
<li><strong>La ligne de commande.</strong> <code>steerbook pruefen steerbook.jwt</code> exécute les mêmes contrôles dans le même ordre. Avec <code>--records &lt;dossier&gt;</code> et <code>--protokolle &lt;dossier&gt;</code>, il recompte.</li>
</ul>
<p>La page est produite par l’outil plutôt qu’hébergée ici : elle porte donc toujours les règles de la version que vous avez installée.</p>

<h2 id="checks">Ce qui est contrôlé, dans cet ordre</h2>
<ol>
<li>La taille (au plus [[max_chars]] caractères).</li>
<li>La signature : RS256, clé issue du <code>did:jwk</code>, au moins 2048 bits, aucun en-tête supplémentaire.</li>
<li>La forme : types, contexte, champs obligatoires ; la clé appartient à l’émetteur ; les claims correspondent à l’attestation.</li>
<li>La période de validité, et que les règles soient connues.</li>
<li>Chaque résultat a une description et une valeur ; le nombre de sessions égale le nombre d’éléments de preuve.</li>
<li>La révocation, si vous indiquez une liste d’état.</li>
</ol>
<p>Une attestation auto-émise est toujours signalée par un avertissement. C’est voulu : il dit seulement que le titulaire et l’émetteur sont la même personne.</p>

<h2 id="recount">Recompter depuis les relevés et les journaux</h2>
<p>Avec les relevés, le vérificateur contrôle que chaque élément de preuve est présent et signé par l’émetteur, et recalcule tous les résultats à partir d’eux. Avec les journaux de session d’origine, il recompte chaque relevé depuis le journal dont le SHA-256 correspond, sans les champs salés. C’est ce que « reproductible » veut dire ici : qui détient les journaux obtient les mêmes chiffres.</p>

<h2 id="example">Ce que contient une attestation</h2>
<p>Les valeurs ci-dessous sont lues par le script qui construit ce site dans le fichier d’exemple <code>steerbook.json</code> du dépôt.</p>
[[c:cred_table]]

<div class="note">
<h2>Ce que signifie un résultat vert</h2>
<ul>
<li>Cela signifie : l’attestation est inchangée, la signature correspond à la clé qui y figure, et les chiffres concordent avec les éléments de preuve que vous avez fournis.</li>
<li>Cela ne signifie pas que quelqu’un d’autre que le titulaire l’a confirmée.</li>
<li>Cela ne prouve pas que le journal de session lui-même est authentique ; le journal est le propre fichier du titulaire.</li>
<li>Cela ne juge pas si le contrôle était bon.</li>
</ul>
</div>

<h2 id="tested">Comment le vérificateur est testé</h2>
<p>Le vérificateur Python et la page HTML exécutent les mêmes contrôles et sont testés l’un contre l’autre sur les mêmes entrées ; le dépôt compte au total [[n_test_files]] fichiers de test avec [[n_tests]] fonctions de test (la page HTML s’exécute alors dans Node.js). Parmi les cas figurent des attestations falsifiées, expirées, pas encore valables, signées avec une autre clé et révoquées. Une attestation ne peut être révoquée que si son titulaire publie une liste de révocation à une adresse https qui lui appartient ; sinon elle reste valable [[valid_days]] jours.</p>
<p>Ensuite : <a href="[[link:oversight]]">ce qu’est et n’est pas l’attestation de supervision</a> · <a href="[[gh:docs/SPEC.md]]">spécification, section 6</a></p>
""",
}

P["oversight"] = {
    "title": "Contrôle humain de l’IA : ce que Steerbook n’est pas",
    "desc": "L’attestation de supervision compte combien de fois une personne a interrompu ou refusé un agent IA. Ni certification, ni preuve du règlement sur l’IA.",
    "kicker": "Contrôle humain · Règlement sur l’IA",
    "h1": "Contrôle humain des agents IA : ce que Steerbook montre et ce qu’il ne montre pas",
    "lead": "Steerbook peut montrer combien de fois une personne a interrompu un agent IA, refusé l’un de ses appels d’outils ou modifié sa proposition, compté depuis le journal de l’agent lui-même. Il ne montre pas que le contrôle était adéquat, et ce n’est pas une preuve au sens du règlement sur l’IA.",
    "body": """
<h2 id="shows">Ce qu’il peut montrer</h2>
<p>Par session : combien de demandes vous avez tapées, combien de fois vous avez arrêté l’agent, combien d’appels d’outils vous avez refusés et combien de propositions vous avez modifiées avant de les accepter. Sur plusieurs sessions : les mêmes comptes additionnés, avec des taux comme les interventions par heure active. Tout peut être recalculé depuis le journal par quiconque le détient.</p>

<h2 id="levels">L’attestation de supervision</h2>
<p>L’attestation de supervision a le même format que l’attestation Steerbook (dans le code et dans les données, elle s’appelle encore <em>Aufsichtsnachweis</em>). Son niveau est dérivé de vos relevés des [[window_days]] derniers jours par des règles publiques ; un niveau ne vaut que si toutes ses valeurs minimales sont atteintes.</p>
[[c:levels_table]]
<ul>
<li>Interventions désigne ici les interventions, les refus et les reprises en main ensemble.</li>
<li>Un taux de zéro signifie qu’on n’est jamais intervenu. Il n’y a alors pas d’attestation, quel que soit le nombre de sessions, et si le niveau 1 n’est pas atteint, aucune n’est émise ; <code>steerbook aufsicht</code> dit ce qui manque.</li>
<li>Plusieurs jours distincts sont exigés, pour éviter de produire toutes les sessions en une seule journée.</li>
<li>L’attestation est valable [[valid_days]] jours.</li>
<li>Les seuils sont un brouillon et ne sont pas calibrés sur des données réelles. Ils sont publics pour que chacun puisse les contester.</li>
</ul>
[[c:sup_table]]

<div class="note" id="not">
<h2>Ce que ce n’est pas</h2>
<ul>
<li>Ni une certification, ni un sceau, ni une autorisation, ni un examen, ni un cours.</li>
<li>Pas une preuve au sens de l’art. 14 ou de l’art. 26 du règlement sur l’IA.</li>
<li>Pas un registre de personnes ni un procès-verbal de réception.</li>
<li>Auto-émise : titulaire et émetteur sont la même personne. Ce qu’on peut vérifier, c’est qu’elle est inchangée et reproductible depuis les journaux.</li>
</ul>
</div>

<h2 id="limits">Limites des chiffres</h2>
<ul>
<li>Elle compte des événements, pas du jugement. Tout approuver n’atteint jamais un niveau, car un taux de zéro ne donne pas d’attestation. Mais les comptes seuls ne disent pas si une personne a lu ce qu’elle a approuvé.</li>
<li>Elle ne prouve pas que le journal est authentique. Elle prouve que l’attestation concorde avec les journaux remis.</li>
<li>Certains champs sont des heuristiques (corrections, modifications externes, commits, exécutions de tests). Chaque relevé de session les énumère.</li>
<li>Aujourd’hui, seules les sessions de Claude Code sont comptées.</li>
</ul>

<h2 id="ai-act">À propos du règlement sur l’IA</h2>
<p>L’art. 14 du règlement (UE) 2024/1689 exige que les systèmes d’IA à haut risque soient conçus de manière à pouvoir être effectivement supervisés par des personnes physiques. L’art. 26 fixe des obligations pour ceux qui déploient ces systèmes, notamment confier la supervision à des personnes disposant de la compétence, de la formation et de l’autorité nécessaires. Savoir si ces articles s’appliquent à votre cas, et comment, est une question juridique ; Steerbook ne dit rien à ce sujet, et rien sur ce site n’est un conseil juridique.</p>
<p>Ce que Steerbook peut être, si l’on vous le demande : une description recalculable de ce que vous avez fait dans des sessions avec des agents, remise à côté de votre propre documentation. Que cela vaille quelque chose, c’est à celui qui demande d’en décider, pas à Steerbook.</p>
<p>Voir aussi : <a href="[[link:verify]]">vérifier une attestation</a> · <a href="[[gh:src/steerbook/regeln/aufsicht-v0.1.yaml]]">les règles</a> · <a href="[[link:faq]]">questions fréquentes</a></p>
""",
}

P["trailer"] = {
    "title": "Déclarer l’utilisation de l’IA dans un commit : Assisted-by",
    "desc": "Déclarez l’aide d’une IA dans un commit avec un trailer Assisted-by et un paragraphe de changelog tirés d’un relevé Steerbook, sans aucun contenu de la session.",
    "kicker": "Déclaration dans le commit",
    "h1": "Déclarer l’utilisation de l’IA dans un commit avec le trailer Assisted-by",
    "lead": "Certains projets demandent aux contributeurs de dire quand un outil d’IA a aidé à écrire un changement. Steerbook imprime, depuis un relevé de session, le trailer et un court paragraphe de changelog, avec des chiffres mais sans contenu de la session.",
    "body": """
<h2 id="usage">Utilisation</h2>
<p><code>steerbook trailer &lt;record.json&gt; [--zusammenfassung]</code> imprime le trailer et, avec <code>--zusammenfassung</code>, un paragraphe de changelog en anglais devant lui. La sortie ci-dessous est l’exemple du dépôt, produit à partir de l’un des trois relevés d’exemple :</p>
[[c:trailer]]
<ul>
<li><code>Assisted-by:</code> nomme l’outil, sa version et le modèle.</li>
<li><code>Steerbook-Record:</code> est le trailer propre et facultatif de Steerbook, avec l’identifiant du relevé, pour que le relecteur puisse retrouver les chiffres. On l’omet avec <code>--ohne-record</code>.</li>
<li>L’outil n’écrit jamais <code>Signed-off-by</code>. Cette ligne reste la vôtre.</li>
<li>Le texte ne contient que des chiffres. Ni demandes en clair, ni chemins, ni noms de fichiers.</li>
<li><code>git interpret-trailers --parse</code> lit les trailers ; les tests le vérifient pour trois formes de message.</li>
</ul>

<h2 id="auto">L’ajouter automatiquement à chaque commit</h2>
<p><code>steerbook git-hook-install</code> montre ce qu’il installerait ; avec <code>--apply</code> il écrit un hook <code>prepare-commit-msg</code> dans le dépôt. Ensuite chaque <code>git commit</code> reçoit le trailer <code>Assisted-by</code> de la dernière session exécutée dans le même dossier, âgée de 12 heures au plus. Rien n’est ajouté s’il n’y a pas de telle session, pour les merges et les squashs, ni quand le trailer est déjà là (<code>--amend</code> ne le double donc pas). Le hook ne bloque jamais un commit et n’écrase jamais un hook qui n’est pas celui de Steerbook. <code>steerbook git-hook-remove</code> le retire. <code>steerbook trailer --aktuell</code> montre ce qu’il ajouterait.</p>
<p>L’association se fait par le dossier : la session doit avoir tourné dans le dossier où s’exécute <code>git commit</code>, en général la racine du dépôt.</p>

<h2 id="why">Pourquoi cette forme</h2>
<p>La politique sur les outils d’IA du projet LLVM demande un trailer dans le message de commit comme <code>Assisted-by: &lt;name of code assistant&gt;</code> et ne fixe pas le format de la valeur. La documentation du noyau Linux sur le contenu généré ne nomme aucun trailer fixe et demande de la transparence dans le changelog : quels outils, un résumé de l’aide et comment cela a été testé. Steerbook propose les deux : le trailer et un paragraphe avec les chiffres. Les sources sont citées dans <a href="[[gh:docs/TRAILER.md]]">docs/TRAILER.md</a> (lues le 6.11.2026) ; consultez la politique en vigueur de votre projet, qui peut différer.</p>

<h2 id="honest">Ce qu’il ne fait pas</h2>
<ul>
<li>Il ne décide pas si votre projet accepte des changements assistés par IA.</li>
<li>Il ne certifie ni la qualité du changement ni celle de votre relecture.</li>
<li>Il ne lit que des sessions de Claude Code.</li>
</ul>
<p>Ensuite : <a href="[[link:how]]">comment fonctionne Steerbook</a> · <a href="[[link:oversight]]">ce que ce n’est pas</a></p>
""",
}

P["faq"] = {
    "title": "Questions fréquentes sur Steerbook : IA, données, limites",
    "desc": "Réponses courtes sur Steerbook : ce qu’il compte, ce qui quitte votre machine, quels outils il lit, ce qu’il n’est pas et comment vérifier une attestation.",
    "kicker": "Questions fréquentes",
    "h1": "Steerbook : questions fréquentes",
    "lead": "Des réponses nettes, y compris aux questions qui dérangent.",
    "body": "<div class=\"faq\">[[faq]]</div>",
}

L["faq"] = [
    ("Qu’est-ce que Steerbook ?",
     "<p>Un logiciel open source qui compte, depuis le journal de l’agent IA lui-même, ce qu’une personne a fait dans des sessions avec lui (demandes, interruptions, appels d’outils refusés, reprises en main). Il crée des relevés de session signés et des attestations Open Badges 3.0 que chacun peut vérifier. Voir <a href=\"[[link:how]]\">comment ça marche</a>.</p>"),
    ("Peut-on prouver l’utilisation de l’IA ?",
     "<p>Steerbook ne détecte pas si quelque chose a été écrit par une IA. Il documente ce que vous avez fait vous-même dans des sessions avec un agent, compté depuis votre propre journal. C’est une description recalculable de votre participation, pas une preuve de la façon dont un texte ou un code a été produit.</p>"),
    ("Comment prouver le contrôle humain d’un agent IA ?",
     "<p>Avec une attestation Steerbook ou une attestation de supervision que d’autres peuvent vérifier eux-mêmes. Ce sont deux comptes tirés de vos journaux, auto-émis. <a href=\"[[link:oversight]]\">Voici ce que cela montre et ce que cela ne montre pas.</a></p>"),
    ("Steerbook est-il une certification ou une preuve au sens du règlement sur l’IA ?",
     "<p>Non. Ce n’est ni une certification, ni un sceau, ni une preuve au sens de l’art. 14 ou de l’art. 26 du règlement sur l’IA. Les attestations sont auto-émises. <a href=\"[[link:oversight]]\">Ce qu’il montre et ce qu’il ne montre pas.</a></p>"),
    ("Que veut dire « human in the loop » ici ?",
     "<p>Qu’une personne participe aux décisions. Steerbook ne le décide pas : il compte les moments d’une session où des actions de la personne figurent dans le journal : demandes, interruptions, refus, reprises en main.</p>"),
    ("Quelles données quittent ma machine ?",
     "<p>Aucune par défaut. Steerbook n’a ni téléversement ni serveur. Un relevé de session ne contient que des comptes, des horaires et des empreintes, avec des références salées au lieu d’identifiants ; jamais de demandes en clair, de sorties du modèle, de chemins ni de noms de fichiers. Ce que vous envoyez à d’autres, c’est vous qui le décidez.</p>"),
    ("Quels outils d’IA sont pris en charge ?",
     "<p>Aujourd’hui seulement Claude Code (journaux de session JSONL). Un lecteur pour Cursor n’est pas construit, car le format de session de Cursor n’est pas spécifié publiquement et n’enregistre aucun signal de refus. Le format et un corpus de [[n_cases]] cas de conformité sont ouverts pour que d’autres outils ajoutent des lecteurs.</p>"),
    ("Quelqu’un peut-il falsifier les chiffres ?",
     "<p>Un titulaire ne peut pas modifier une attestation signée sans que cela se voie, et qui détient les journaux peut recompter chaque relevé. Mais le journal est le propre fichier du titulaire : Steerbook ne peut donc pas prouver qu’il est authentique. Prenez une attestation pour concordante, reproductible et auto-déclarée, pas pour confirmée.</p>"),
    ("Juge-t-il la qualité de ma supervision de l’agent ?",
     "<p>Non. Il compte des événements. Les niveaux de l’attestation de supervision sont des seuils sur ces comptes ; ils sont un brouillon et ne sont pas calibrés sur des données réelles.</p>"),
    ("Faut-il un compte ou un registre ?",
     "<p>Non. Votre clé est un <code>did:jwk</code> dans un portefeuille local ; il n’y a ni registre en réseau, ni liste de personnes, ni procès-verbal de réception.</p>"),
    ("Combien de temps une attestation est-elle valable, et peut-on la révoquer ?",
     "<p>[[valid_days]] jours. La révocation est facultative : elle ne fonctionne que si vous publiez une W3C Bitstring Status List à une adresse https qui vous appartient.</p>"),
    ("Comment vérifier une attestation que j’ai reçue ?",
     "<p>Avec <code>steerbook pruefen</code> ou avec la page de vérification sans réseau qu’écrit <code>steerbook pruefseite</code>. Voir <a href=\"[[link:verify]]\">vérifier une attestation</a>.</p>"),
    ("Comment déclarer l’aide d’une IA dans un commit ?",
     "<p><code>steerbook trailer</code> imprime un trailer <code>Assisted-by</code> et un paragraphe de changelog. Voir <a href=\"[[link:trailer]]\">déclarer l’utilisation de l’IA dans les commits</a>.</p>"),
    ("Quelle est la licence ?",
     "<p>Le code est sous Apache-2.0. La spécification, le schéma, les règles et le corpus sont sous CC BY 4.0. Le code est sur <a href=\"[[ghroot]]\">GitHub</a>.</p>"),
    ("Existe-t-il un service hébergé ?",
     "<p>Non. Le dépôt contient un outil en ligne de commande et une page de vérification. Ce site est de la documentation.</p>"),
]
