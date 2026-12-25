*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME9_002
...    @requirements: SSS_TOME9_REQ_009, SSS_TOME9_REQ_088, SSS_TOME9_REQ_072, SSS_TOME9_REQ_067,
...    SSS_TOME9_REQ_087, ${exigences_cas_5}, SSS_TOME9_REQ_077, SSS_TOME9_REQ_063,
...    SSS_TOME9_REQ_081, SSS_TOME9_REQ_042
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_TOME9_REQ_052
${base_cas_6}    SSS_TOME9_REQ_072
${exigences_cas_6}    ${base_cas_6}, SSS_TOME9_REQ_077
${exigences_cas_8}    SSS_TOME9_REQ_077

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME9_REQ_009
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Contrôler les journaux
    Lancer le scénario nominal
    ...    requirements=SSS_TOME9_REQ_088, SSS_TOME9_REQ_072

Rejouer la séquence opérateur 3
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_067    mode=nominal
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 4
    Contrôler les journaux
    ...    requirements=SSS_TOME9_REQ_087

Vérifier l'affichage de l'IHM 5
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=${exigences_cas_5}
    Provoquer le cas dégradé

Rejouer la séquence opérateur 6
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_6}, SSS_TOME9_REQ_088

Rejouer la séquence opérateur 7
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME9_REQ_063
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 8
    Contrôler les journaux
    Lancer le scénario nominal    requirements=${exigences_cas_8}    retries=3
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 9
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME9_REQ_081

Lancer le scénario nominal 10
    Rejouer la séquence opérateur
    Contrôler les journaux    requirements=SSS_TOME9_REQ_042

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
