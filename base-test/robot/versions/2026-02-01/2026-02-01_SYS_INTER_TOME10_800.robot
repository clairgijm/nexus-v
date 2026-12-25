*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME10_800
...    @author: C. Bernard
...    @writingStatus: en cours
...    @comment: cas limite
...    @requirements: SSS_TOME1_REQ_091, SSS_TOME1_REQ_134, SSS_TOME1_REQ_035, ${exigences_cas_4}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${base_cas_4}    SSS_TOME1_REQ_042
${exigences_cas_4}    ${base_cas_4}

*** Test Cases ***
Rejouer la séquence opérateur 1
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME1_REQ_091,SSS_TOME1_REQ_134    mode=nominal

Lancer le scénario nominal 2
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_035

Couper puis rétablir la liaison 3
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    requirements=SSS_TOME1_REQ_134

Contrôler les journaux 4
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_4}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
