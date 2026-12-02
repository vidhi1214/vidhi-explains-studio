# Java Arrays narration

चलो, सीधे code में देखते हैं। मेरे पास एक अरे है ‘scores’। अगर मुझे पहला score चाहिए, तो शुरुआत से कितने कदम आगे जाना पड़ेगा? एक भी नहीं। इसलिए पहला element हमेशा zero पर होता है।

मान लो scores में चार numbers हैं। बारह, अठारह, पच्चीस और इकतीस। पहले number पर हम पहले से हैं। इसलिए scores के square brackets में zero लिखेंगे, तो बारह मिलेगा। अठारह के लिए एक कदम आगे जाना पड़ेगा। उसका index one है। और इकतीस? उस तक पहुँचने के लिए तीन कदम आगे जाना पड़ेगा। उसका index three है।

अब यहाँ दो चीज़ें हैं। Length बताती है कि अरे में कुल कितने elements हैं। Index बताता है कि शुरुआत से कितने कदम आगे जाना है। हमारे पास चार elements हैं, इसलिए length four है। लेकिन आख़िरी index three है।

अब सोचो, अगर loop में condition है कि i, length से छोटा या उसके बराबर हो सकता है, तो क्या होगा? जब i four होगा, Java index four पर score ढूँढेगा। वहाँ कोई element है ही नहीं। इसलिए Java Array Index Out Of Bounds Exception देता है।

तो condition में क्या बदलेंगे? बराबर वाला हिस्सा हटा देंगे। अब loop तभी चलेगा जब i, length से छोटा होगा। यानी zero, one, two, three। और आख़िरी score मिलेगा इकतीस।
