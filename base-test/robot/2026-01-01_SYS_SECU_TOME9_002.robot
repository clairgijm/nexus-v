*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME9_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME9_REQ_077, SSS_TOME9_REQ_052
${exigences_cas_2}    SSS_TOME9_REQ_081
${exigences_cas_3}    SSS_TOME9_REQ_087
${exigences_cas_4}    SSS_TOME9_REQ_009,SSS_TOME9_REQ_088,SSS_TOME9_REQ_087

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_1}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 2
    Documentation    @requirements: ${exigences_cas_2} SSS_TOME9_REQ_072
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_3} SSS_TOME9_REQ_042 SSS_TOME9_REQ_063
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4}
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME9_REQ_063 SSS_TOME9_REQ_067 SSS_TOME9_REQ_088
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
